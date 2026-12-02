-- Users for development and tests. Passwords: alice123, bob123, admin123
INSERT INTO users (id, email, display_name, role, password_hash) VALUES
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa1', 'alice@example.com', 'Alice', 'visitor',
     '$argon2id$v=19$m=65536,t=3,p=4$qehDQ/zZzP9kYSHlkks63A$wVMko9PbyDs9iX/uMbOAE25I8RTU3d9mTY2hNpg3uyY'),
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa2', 'bob@example.com',   'Bob',   'visitor',
     '$argon2id$v=19$m=65536,t=3,p=4$D9IrWwHUD42g75n8fYunkw$x6uEOmC0+m6yyFKAUlY4wwim7jO4A+KOdRoGTjEV1VM'),
    ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaa3', 'admin@example.com', 'Admin', 'admin',
     '$argon2id$v=19$m=65536,t=3,p=4$SjLpht+rWvzFNxr3rcWhbg$kKCLOPKvWHg30aPnt09mFqiowPhzRN2TFV5miwz8IZs')
ON CONFLICT (id) DO UPDATE SET password_hash = EXCLUDED.password_hash;
