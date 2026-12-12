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
- The Actions log shows which sources worked. Reddit often blocks automated requests.
- To change what counts as a match, edit `CATEGORIES` near the top of `fetch_jobs.py`.
