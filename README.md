# TPPO - Tombol Panik Perdagangan Orang

#### Video Demo: https://youtu.be/NZGS8ZEPHUM
#### Author: Mohd Agus Murwanto - Jakarta, Indonesia - 3 December 2026
#### GitHub: magusmurwanto_crypto | edX: magusmurwanto

---

## Table of Contents
- [Description](#description)
- [The Problem](#the-problem)
- [The Solution](#the-solution)
- [Main Features](#main-features)
- [How It Works - User Journey](#how-it-works---user-journey)
- [Technologies Used](#technologies-used)
- [File Structure](#file-structure)
- [Database Design](#database-design)
- [Routes / How The App Works](#routes--how-the-app-works)
- [How To Run This Project](#how-to-run-this-project)
- [How To Test](#how-to-test)
- [Design Decisions](#design-decisions)
- [Security & Privacy](#security--privacy)
- [Challenges I Faced](#challenges-i-faced)
- [Future Improvements](#future-improvements)
- [Conclusion](#conclusion)

---

#### Description:

TPPO is a web application to help victims and witnesses of human trafficking in Indonesia.
TPPO stands for Tindak Pidana Perdagangan Orang.

Many victims are afraid to report because they are scared, they don't know who to trust, and they don't want their identity to be known. This app solves that problem by giving them a safe, fast, and anonymous way to ask for help.

The main idea is simple: If you are in danger, you just press one button, fill in your City and your Story, and your report is saved safely. You do not need to write your real name.

I built this project for my CS50x 2026 Final Project because I want technology to save lives, not just to make life easier.

---

## The Problem

1.  Human trafficking is a serious crime in Indonesia. Many victims are women and children.
2.  Victims are often threatened by traffickers, so they are afraid to go to the police.
3.  Reporting is usually complicated: long forms, must give full name, must have ID card, must come in person.
4.  Many people in villages don't know the signs of trafficking and don't know where to ask for help.
5.  When someone is in an emergency, they panic. They don't have time to read a long website.

## The Solution

TPPO makes reporting as easy as pressing a panic button:

- No login
- No real name
- No long form
- Only 2 fields: Kota (City) and Cerita (Story)
- One click to submit
- Report is saved immediately and safely in the database

---

## Main Features

### 1. Home Page / Emergency Button (`index.html`)
The first page shows a big red emergency button. This is made for panic situations, so anyone can understand it immediately, even if they are scared or cannot read well. The button is big, red, and in the middle of the screen.

### 2. Anonymous Report Form (`lapor.html`)
User only needs to fill:
- `Kota` (City) - Where the incident happened
- `Cerita` (Story) - What happened, in their own words

No name, no phone number, no email, no login is required. This protects the victim's identity.

After submitting, user sees a success message: "Laporan Anda telah terkirim. Anda aman."

### 3. Admin Dashboard
Admin can see all incoming reports in one place, to check which city needs help first and to follow up on the case. Admin can see the date, city, and story of each report.

### 4. Education Page (`edukasi.html`)
This page explains in simple Indonesian language:
- What is human trafficking?
- What are the signs? Example: job offer that is too good, passport taken away, forced to work without pay, cannot go home.
- What to do if you see it?
- Where to get help in Indonesia?

This is important because prevention is better than rescue.

### 5. Database Storage (`tombol_aman.db`)
All reports are saved in a SQLite database so no report is lost, even if the server restarts.

---

## How It Works - User Journey

**For Victim / Witness:**
1. Open TPPO website
2. Click the big red "TOMBOL AMAN" / "LAPOR SEKARANG" button
3. Fill Kota and Cerita
4. Click Kirim
5. Done. Report is saved.

**For Admin / Helper:**
1. Open Dashboard
2. See list of all reports
3. Check newest reports first
4. Follow up with local rescue team / police / NGO

---

## Technologies Used

- **Python 3 & Flask** - For the backend server, routing, and logic
- **HTML5 & CSS3** - For the front-end design, responsive for mobile
- **Jinja2** - For connecting Python data to HTML templates
- **SQLite3** - For storing reports in `tombol_aman.db`
- **Git & GitHub** - For version control
- **GitHub Codespaces / VS Code** - For development
- **YouTube** - For video demo

Why Flask? Because Flask is simple, lightweight, and perfect for a fast emergency app. I don't need a heavy framework for this.

---

## File Structure

---

## Database Design

Table name: `laporan` / `reports`

| Column | Type | Description |
| --- | --- | --- |
| id | INTEGER PRIMARY KEY | Unique ID for each report, auto-increment |
| kota | TEXT | City where incident happened |
| cerita | TEXT | Story from victim / witness |
| tanggal | TIMESTAMP | Date and time when report was submitted |

---

## Routes / How The App Works

| Route | Method | Function |
| --- | --- | --- |
| `/` | GET | Show Home Page with emergency button |
| `/lapor` | GET, POST | Show form (GET), Save report to database (POST) |
| `/edukasi` | GET | Show education page about TPPO |
| `/dashboard` | GET | Show all reports for admin |

---

## How To Run This Project

1. Clone this repository:

---

## Database Design

Table name: `laporan` / `reports`

| Column | Type | Description |
| --- | --- | --- |
| id | INTEGER PRIMARY KEY | Unique ID for each report, auto-increment |
| kota | TEXT | City where incident happened |
| cerita | TEXT | Story from victim / witness |
| tanggal | TIMESTAMP | Date and time when report was submitted |

---

## Routes / How The App Works

| Route | Method | Function |
| --- | --- | --- |
| `/` | GET | Show Home Page with emergency button |
| `/lapor` | GET, POST | Show form (GET), Save report to database (POST) |
| `/edukasi` | GET | Show education page about TPPO |
| `/dashboard` | GET | Show all reports for admin |

---

## How To Run This Project

1. Clone this repository:
2. Install Flask:
3. Run the app:
4. Open in browser:

---

## How To Test

1. Open home page - Check if big red button shows correctly.
2. Click "Lapor" - Check if form opens.
3. Fill Kota = "Jakarta", Cerita = "Test laporan" - Click Kirim - Check if success message appears.
4. Check database - Open `tombol_aman.db`, check if new report is saved.
5. Open Edukasi page - Check if all text is readable.

All tests passed.

---

## Design Decisions

- **Red color:** Red means danger and emergency. People notice it fast.
- **Big button:** In an emergency, people cannot click a small link.
- **Only 2 fields:** Less fields = faster rescue.
- **Indonesian language:** Because the victims are in Indonesia.

---

## Security & Privacy

- No personal data is collected. No name, no NIK, no phone number.
- Reports are stored locally in SQLite, not shared to third parties.
- This app is for reporting and education only, not a replacement for police. In a real emergency, victims should still call 110 (Police) or 119 (Ambulance) in Indonesia.

---

## Challenges I Faced

1. Flask routing - I learned to use `render_template()` and `templates/` folder.
2. Database - At first reports were not saving. I fixed it by committing after insert.
3. CS50 Submission - I learned Final Project is submitted via GitHub and CS50 Form, not via `check50`.
4. Video - I had to explain my project in English in under 3 minutes.

---

## Future Improvements

- Location detection with GPS
- WhatsApp notification to rescue team
- Multi-language support (Indonesian and English)
- Login for verified NGOs and police only

---

## Conclusion

TPPO is a small app with a big hope: to give a voice to people who are afraid to speak.

I learned Python, Flask, HTML, SQL, and Git from CS50, and I used all of them in this project. I hope one day this app can really help someone in Indonesia feel safe.

Thank you CS50, thank you Professor David Malan, and thank you to everyone who watched my video.

**This was CS50x 2026 Final Project.**
**By Mohd Agus Murwanto, Jakarta, Indonesia.**
