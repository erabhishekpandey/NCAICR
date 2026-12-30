# NCAICR website with admin panel

This folder holds the new website. It is written in Python (Django). The `docs` folder beside this one holds a copy of it for GitHub Pages, without the parts that need a server.

GitHub Pages can only show fixed pages. It can't run Python, store applications or offer a login, so this site needs a Python host.

## Put it online

### PythonAnywhere (free to start)

1. Make an account at pythonanywhere.com. Your address will be `yourname.pythonanywhere.com`, so choose the username with care.
2. Open **Consoles**, start a **Bash** console and paste these two lines. Change `yourname` first.

   ```bash
   git clone --depth 1 https://github.com/erabhishekpandey/ncaicr.git
   bash ncaicr/web/install.sh yourname.pythonanywhere.com
   ```

   It asks you to choose a username and password. This is the owner login for the panel.
3. Open the **Web** tab, press **Add a new web app**, choose **Manual configuration** and the newest Python version. It must be the same version that `python3 --version` shows in the console, and at least 3.12.
4. Do what the installer printed at the end: set the virtualenv path, and replace the text of the WSGI configuration file.
5. Press **Reload**. Turn on **Force HTTPS** on the same tab.

Limits of the free plan: no own domain name, 512 MB of space, and you must press a renew button each month. Free accounts can also reach only the outside services on PythonAnywhere's list. The weather service `api.open-meteo.com` did not appear on it in December 2026. Until PythonAnywhere adds it (you can ask on their forum) or you move to a paid plan, the climate page shows normal rainfall without the 14-day forecast.

### Render (paid, less typing)

1. Make an account at render.com and connect GitHub.
2. Choose **New**, then **Blueprint**, and pick this repository. Render reads `render.yaml`.
3. Enter an `OWNER_USERNAME` and an `OWNER_PASSWORD` of at least 10 characters.

Render then updates the site after each change to the `main` branch. Check the current price before you confirm.

## Use the panel

Open `/panel/` on your site and log in.

| To do this | Go to |
| --- | --- |
| Post news, with a photo | Home, under "Share something" |
| Add or change projects, team members, events, photos, partners | The menu on the left |
| Open or close an internship or lab role | Internships and roles. Set a deadline, or untick "Show on the website" |
| Read applications and CVs | Applications |
| Change the name, phone, home page text or notice bar | Website settings |
| Give a colleague a login | Staff logins |

An **editor** adds and edits content. An **owner** also manages settings, logins and applications. Give an editor access to applications only if they review applicants, because CVs are private.

If an owner forgets their password, run this in the console, from the `web` folder: `venv/bin/python manage.py changepassword USERNAME`.

## Switch on the AI consultant

The page says "opens soon" until you add a key.

1. Make an account at platform.claude.com, add credit and create an API key. Set a monthly spending limit there.
2. Put the key in the `.env` file as `ANTHROPIC_API_KEY=...`, or in the host's environment settings on Render. Never put it in GitHub.
3. Reload the site.

Each answer costs money. `ADVISOR_DAILY_LIMIT` caps the answers for all visitors in a day (100 unless you change it) and `ADVISOR_VISITOR_LIMIT` caps one visitor (10). `ADVISOR_MODEL` changes the Claude model. The default model, `claude-opus-5-6`, needs 30-day data retention on the Claude account.

## Email alerts

Applications and messages always reach the panel. To get an email too, set `EMAIL_HOST`, `EMAIL_HOST_USER` and `EMAIL_HOST_PASSWORD`. For Gmail, the host is `smtp.gmail.com` and the password must be an app password.

## Back up

Everything you add is in one folder: `web/data`, or the `DATA_DIR` you set. It holds the database, photos and CVs. Download a copy every month, and keep it private because it contains applicants' details.

## Update

On PythonAnywhere, open a Bash console, run the two lines below, then press **Reload**. Your content stays.

```bash
cd ~/ncaicr && git pull
bash web/install.sh
```

## Settings

`.env.example` lists the settings. `CLIENT_IP_HEADER` names the header in which the host passes the visitor's address. The limits on logins and forms use it. Set it only to a header that the host itself writes.

## Run it on your own computer

```bash
cd web
python3 -m venv venv && venv/bin/pip install -r requirements.txt
export DEBUG=1
venv/bin/python manage.py setup_site
venv/bin/python manage.py createsuperuser
venv/bin/python manage.py runserver
venv/bin/python manage.py test
```

## Where the numbers come from

- Normal rainfall and temperature: Department of Hydrology and Meteorology and World Meteorological Organization normals for 1991 to 2020, copied from the tables on each town's Wikipedia page. Compare them with DHM before you quote them in a report. See `core/data/climate.json`.
- Crop calendar: the source is saved with each entry. See `core/data/crops.json`, and edit entries in the panel.
- Forecast: Open-Meteo.
- Water need: the FAO 56 method. Two tests repeat FAO's own worked examples.
- The 140 mm in 24 hours warning is the official level. The other warning levels are NCAICR's own, and the page says so.
