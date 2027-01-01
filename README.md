# SuitUp

A resume tailoring tool for job applications: save job postings, review suggested resume edits, and keep a tailored resume for each posting.

## What it does
- Web app for managing resumes and job postings
- Browser extension that works alongside job pages
- FastAPI backend with routes for jobs, documents, and model backed help
- Google Docs and Drive routes in the backend for working with resume documents

## Who it is for
Job seekers who tailor their resume to each posting and want those versions kept in one place.

## Status
In development. Not deployed yet, so there is no live demo.

## Tech stack
TypeScript frontend (a React web app and a browser extension), with a FastAPI backend in Python. The backend has a models directory, but its requirements list no database driver, so persistence is unverified. The backend also declares OpenAI and Anthropic packages and has model routes; treat that help as in development, not as a finished feature.

## Getting started
Backend:

```sh
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Web app:

```sh
cd webapp
npm install
npm run dev
```

Run the Python resume-tailoring and backend hardening tests:

```sh
python3 -B -m unittest discover -s tests
```
