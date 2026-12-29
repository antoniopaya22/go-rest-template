package auth_test

import (
	"context"
	"testing"
	"time"

	"github.com/antoniopaya22/go-rest-template/v3/internal/app/apptest"
	"github.com/antoniopaya22/go-rest-template/v3/internal/auth"
	"github.com/antoniopaya22/go-rest-template/v3/internal/config"
	"github.com/antoniopaya22/go-rest-template/v3/internal/platform/errs"
)

// oneUser is a directory where every login is the same user.
type oneUser auth.Identity

func (u oneUser) Authenticate(context.Context, string, string) (auth.Identity, error) {
	return auth.Identity(u), nil
}

func (u oneUser) Identity(context.Context, int64) (auth.Identity, error) {
	return auth.Identity(u), nil
}

// A revocation that arrives while a refresh is still running has to wait for it
// and include the token it creates. Otherwise that token outlives the logout, or
// the reuse that should have ended the session.
func TestRevocationIncludesRunningRefresh(t *testing.T) {
	t.Parallel()

	tests := []struct {
		name string
		// revoke gets the token used by the running refresh and the one before it.
		revoke  func(ctx context.Context, service *auth.Service, current string, previous string) error
		wantErr bool
	}{
		{"logout", func(ctx context.Context, service *auth.Service, current string, _ string) error {
			return service.Logout(ctx, current)
		}, false},
		{"same token", func(ctx context.Context, service *auth.Service, current string, _ string) error {
			_, err := service.Refresh(ctx, current)
			return err
		}, true},
		{"older token", func(ctx context.Context, service *auth.Service, _ string, previous string) error {
			_, err := service.Refresh(ctx, previous)
			return err
		}, true},
	}

	apptest.Each(t, func(t *testing.T, env *apptest.Env) {
		userID, _ := env.User("rotating")
		signer, err := auth.NewSigner(config.Auth{
			Algorithm: config.AlgorithmHS256, Secret: "test-secret", Issuer: "test", AccessTokenTTL: time.Minute,
		})
		if err != nil {
			t.Fatalf("NewSigner: %v", err)
		}
		db := env.OpenDB()
		service := auth.NewService(db, oneUser{UserID: userID, Role: auth.RoleUser}, signer, time.Hour)

		for _, tt := range tests {
			t.Run(tt.name, func(t *testing.T) {
				ctx, cancel := context.WithTimeout(t.Context(), 10*time.Second)
				defer cancel()

				previous, err := service.Login(ctx, "rotating", "")
				if err != nil {
					t.Fatalf("Login: %v", err)
				}
				current, err := service.Refresh(ctx, previous.RefreshToken)
				if err != nil {
					t.Fatalf("Refresh: %v", err)
				}

				var next auth.TokenPair
				revoked := make(chan error, 1)

				// Refresh joins this transaction, so its changes stay uncommitted
				// until the function returns.
				err = db.InTx(ctx, func(txCtx context.Context) error {
					var err error
					if next, err = service.Refresh(txCtx, current.RefreshToken); err != nil {
						return err
					}

					go func() { revoked <- tt.revoke(ctx, service, current.RefreshToken, previous.RefreshToken) }()

					select {
					case err := <-revoked:
						t.Errorf("the revocation did not wait for the refresh: error = %v", err)
						revoked <- err
					case <-time.After(200 * time.Millisecond):
					}
					return nil
				})
				if err != nil {
					t.Fatalf("Refresh in a transaction: %v", err)
				}

				if err := <-revoked; errs.Is(err, errs.CodeUnauthorized) != tt.wantErr || (err != nil) != tt.wantErr {
					t.Errorf("revocation: error = %v, want unauthorized %t", err, tt.wantErr)
				}
				if _, err := service.Refresh(ctx, next.RefreshToken); !errs.Is(err, errs.CodeUnauthorized) {
					t.Errorf("the token of the running refresh still works: error = %v, want unauthorized", err)
				}
			})
		}
	})
}
