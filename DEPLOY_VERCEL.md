# Deploy the Sightry public website

Vercel serves only `site/`. It does not deploy the local FastAPI dashboard, camera node, SQLite data, person library, reference images, or model files.

The `/demo/` page mirrors the tested `mock:synthetic` source and alert gate in browser-only JavaScript. It does not request a camera, load a face model, or persist frames.

Run `python scripts/verify_website.py`, then deploy with `vercel --prod --yes`.
