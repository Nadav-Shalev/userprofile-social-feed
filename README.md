# Assignment 2 - User Profile Social Feed

**Author:** Nadav Shalev Yosef

A full-stack web application built with Flask, MySQL, and vanilla HTML/CSS/JavaScript.
Users can browse a global post feed, view user profiles, search for users, register, create posts, and filter posts by tag.

---

## Changes from Assignment 1

Assignment 1 was a static user profile page that fetched data from an external API.
Assignment 2 expands it into a complete social feed application:

- The static profile page was replaced with a dynamic full-stack app
- Added a Flask backend with a REST API
- Added a MySQL database to store users, posts, and tags
- Added a global home feed showing all posts
- Added user profile routing (`/user/<id>`)
- Added posts per user on their profile page
- Added tags on posts and dedicated tag pages (`/tag/<name>`)
- Added user search by name, username, or email
- Added a register new user form
- Added a create new post form
- Added input validation on both frontend and backend
- Added pagination with infinite scroll on all feeds
- Added mock fallback mode when the database is unavailable

---

## Main Features

- **Home feed** - shows all posts from all users, sorted by newest first
- **User profiles** - view a user's info and their posts at `/user/<id>`
- **Search users** - live search dropdown in the header by name, username, or email
- **Register new user** - fill in name, username, email, and optional bio
- **Create new post** - submit a post using your email address, with optional tags
- **Tags and tag pages** - click any tag to see all posts with that tag at `/tag/<name>`
- **Show more / Show less** - long post bodies are truncated with an expandable toggle
- **Pagination / infinite scroll** - posts load in batches of 10 as you scroll down
- **Avatars** - auto-generated using DiceBear and stored in the database
- **Mock data fallback** - if the database is unavailable, the app serves built-in mock data

---

## Technologies Used

### Backend

- Python 3.13
- Flask 3.1.3
- mysql-connector-python 9.6.0
- python-dotenv 1.2.2
- requests 2.32.5
- flask-cors 6.0.2

### Frontend

- HTML
- CSS
- JavaScript (vanilla)

### Tools

- dbdiagram.io - database diagram
- Postman - API testing
- VS Code - code editor
- Browser DevTools - frontend debugging
- Git / GitHub - version control

---

## Database

The database has four tables:

| Table | Description |
| --- | --- |
| `users` | Stores user accounts (name, username, email, bio, avatar) |
| `posts` | Stores posts written by users (title, body, created_at) |
| `tags` | Stores unique tag names |
| `posts_tags` | Junction table linking posts to tags (many-to-many) |

### Relationships

- Each user can have many posts
- Each post belongs to one user
- Each post can have many tags
- Each tag can belong to many posts through the `posts_tags` table

The file `database/schema.sql` creates the full database structure and can be run directly in MySQL.

---

## Setup Instructions

### Step 1 - Clone or open the project

Open the project folder in your editor.

### Step 2 - (Optional) Create and activate a virtual environment

```bash
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate  # Mac/Linux
```

### Step 3 - Install backend requirements

```bash
cd userprofile-backend
pip install -r requirements.txt
```

The required packages and versions are:

| Package | Version |
| --- | --- |
| Flask | 3.1.3 |
| flask-cors | 6.0.2 |
| mysql-connector-python | 9.6.0 |
| python-dotenv | 1.2.2 |
| requests | 2.32.5 |

### Step 4 - Create the database

Open MySQL and run the file `database/schema.sql` to create the database and all tables.

### Step 5 - Create the `.env` file

Inside `userprofile-backend/`, create a file named `.env` with the following content:

```ini
DB_HOST=localhost
DB_USER=your_mysql_user
DB_PASSWORD=your_mysql_password
DB_NAME=userprofile_db
```

### Step 6 - Run the Flask app

```bash
python app.py
```

### Step 7 - Open in browser

```text
http://localhost:5000
```

---

## Mock Fallback Mode

If the database is not configured or the connection fails, the backend automatically falls back to `mock_data.py`.

In mock mode:

- Browsing the home feed works
- User profiles work (users with IDs 1–5)
- Search works
- Tag pages work
- **Write actions are disabled** - registering and creating posts will return an error message

This allows the app to be demoed without a database connection.

---

## Validation Rules

| Field | Rule |
| --- | --- |
| Post title | Maximum 150 characters |
| Post body | Maximum 5000 characters |
| Tags per post | Maximum 10 tags |
| Username | Maximum 50 characters |
| Username | Letters, numbers, underscores, and dots only - no spaces |
| Email | Must contain `@` and `.` |
| Email and username | Must be unique across all users |
| Required fields | Checked on both frontend and backend |

---

## Screenshots

### Database Diagram

The entity-relationship diagram of the four database tables, created with dbdiagram.io.
It shows the `users`, `posts`, `tags`, and `posts_tags` tables and their relationships:
a user can have many posts, a post can have many tags, and the `posts_tags` junction table connects posts and tags in a many-to-many relationship.
Foreign keys enforce referential integrity between the tables.

![Database Diagram](screenshots/DB-diagram.png)

---

### Home Page

The main page of the app at `http://localhost:5000`.
It shows the global feed - all posts from all users sorted by newest first.
Each post card displays the author's avatar, username (linked to their profile), the post title, body, date, and clickable tags.
Long post bodies are automatically truncated with a "Show more" button.
New posts load automatically as you scroll down (infinite scroll, 10 posts per batch).
The header includes a search bar, a "New Post" button, and a "Register" button.

![Home Page](screenshots/home-page.png)

---

### User Profile

The user profile page at `/user/<id>`.
It shows the user's avatar, full name, username, email, and bio loaded from the database via `GET /api/user/<id>`.
Below the profile info, the user's posts are listed in order from newest to oldest.
Clicking the author name on any post card in the feed navigates to this page.
If a user ID does not exist, a "User not found" message and a Register button are shown instead.

![User Profile](screenshots/user-profile.png)

---

### New Post Form

The post creation form that opens when clicking the "+ New Post" button in the header.
The user enters their email address (used to identify the author), a title, a body, and optional comma-separated tags.
Character counters are shown for the title (max 150) and body (max 5000).
On success, the form closes and the page redirects to the home feed so the new post is visible.
The email, title, and body fields are validated on both the frontend and the Flask backend.

![New Post Form](screenshots/new-post-form.png)

---

### Register Form

The user registration form that opens when clicking the "Register" button in the header.
The user fills in their full name, username, email, and an optional bio.
Validation rules are enforced on both sides: username must be unique and can only contain letters, numbers, underscores, and dots; email must be unique and valid; name and bio have character limits.
On success, a DiceBear avatar is generated automatically from the username and saved to the database.
The form can also be opened from the search dropdown when a user searches for a name that does not exist.

![Register Form](screenshots/register-form.png)

---

### Search Dropdown

The live user search dropdown that appears when typing in the search bar in the header.
Results are fetched from `GET /api/users/search?q=...` and update as you type.
Each result shows the user's full name and username and is clickable to navigate to their profile.
If no users match the query, the dropdown shows a "User Not Found" message, a suggestion to register with that username, and a Register button that opens the registration form with the username field pre-filled.
The dropdown supports scroll-based pagination if there are more than 10 results.

![Search Dropdown](screenshots/search-dropdown.png)

---

### Tag Page

The tag feed page at `/tag/<name>`.
It shows all posts that have a specific tag, sorted by newest first, with the same infinite scroll behaviour as the home feed.
The tag name is shown as the feed title at the top.
Tag pages are reached by clicking any tag link (e.g. `#python`) on a post card from the home feed or a user profile.
Posts on tag pages also display all their other tags, so you can navigate between related topics.

![Tag Page](screenshots/tag-page.png)

---

## Notes

- The `.env` file is not included in the repository for security reasons
- Use the `.env` example in the Setup Instructions section above as a template
- The app runs on `http://localhost:5000` by default
- `database/schema.sql` must be run in MySQL before starting the app
