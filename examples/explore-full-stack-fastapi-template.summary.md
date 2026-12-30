A ready-made web application template: a FastAPI API with PostgreSQL and a React dashboard, with login, sign-up, password recovery and user administration. The code is solid, but the default passwords must be changed and a few points reviewed before publishing.

- Production has a single web service: FastAPI itself serves the API and the built dashboard. [see in text](<#passage=FastAPI itself serves the built frontend>)
- Login returns a JWT valid for 8 days, kept in the browser, with no refresh token. [see in text](<#passage=signed with SECRET_KEY (HS256) and valid for 8 days>)
- The default deployment is FastAPI Cloud through GitHub Actions, which runs the migrations before every deploy. [see in text](<#passage=applies the Alembic migrations to PostgreSQL and creates the first superuser>)
- The committed `.env` holds `changethis` passwords; the backend refuses them outside development. [see in text](<#passage=holds three changethis values>)
- With `FASTAPI_ENV=development`, a route that creates users without login is active. [see in text](<#passage=creates users without requiring a token>)
- There is no login attempt limit and no token revocation in the code read.
