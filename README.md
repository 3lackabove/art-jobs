# Art Gig Radar

## Put it online (free, about 10 minutes, a computer is easiest)
1. Create a free account at github.com, then a new **public** repository called `art-jobs`.
2. In the repository: **Settings > Pages > Source: GitHub Actions**.
3. **Add file > Upload files**: upload `fetch_jobs.py`, `README.md` and the whole `site` folder. Commit.
4. **Add file > Create new file**, type the name `.github/workflows/update.yml`, paste in that file's contents, commit.
5. Open the **Actions** tab and wait for the green tick.
6. Your site: `https://YOUR-USERNAME.github.io/art-jobs/`

## Good to know
- Updates are scheduled every 30 minutes. GitHub can run them late at busy times.
- GitHub pauses schedules in a repository with no activity for 60 days. Re-enable it in the Actions tab.
- Alerts work only while the page is open in a browser that supports them.
- The Actions log shows which sources worked. Reddit is not fetched: it has closed its feeds and new API access. Use the Reddit links on the page.
- To change what counts as a match, edit `CATEGORIES` near the top of `fetch_jobs.py`.

## Add X (Twitter), optional and paid
1. At console.x.com create a developer account and app, buy a small amount of credit, and copy the **Bearer Token**.
2. In your repository: **Settings > Secrets and variables > Actions > New repository secret**. Name `X_BEARER_TOKEN`. Never put the token in a file.
3. X charges about $0.005 per post returned. By default it is checked every 6 hours, 10 posts at most (about $6 a month at most).
   To change that, add a repository **variable** `X_INTERVAL_MINUTES` (60 means up to about $36 a month, 30 up to about $72).
