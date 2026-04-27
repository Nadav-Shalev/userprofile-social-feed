"""
seed_data.py — Populate the social_app database with test data.

Usage:
    cd userprofile-backend
    python seed_data.py

Notes:
    - Users are skipped if their username or email already exists.
    - Tags use INSERT IGNORE, so duplicates are safe.
    - Posts are only inserted if the database has fewer than 99 posts.
      To re-seed posts, run:
          DELETE FROM posts_tags; DELETE FROM posts;
      in your MySQL client, then run this script again.
"""

import os
import random
from datetime import datetime, timedelta

import mysql.connector
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

DICEBEAR_URL = "https://api.dicebear.com/7.x/avataaars/svg"


def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


# ── Users ─────────────────────────────────────────────────────────────────────
# (name, username, email, bio)

USERS = [
    ("Alice Johnson",    "alice_j",       "alice@example.com",        "Software developer who loves Python and coffee."),
    ("Bob Martinez",     "bobm",          "bob.martinez@example.com", "Full-stack dev. Building things on the web since 2010."),
    ("Clara Chen",       "clarachen",     "clara.chen@example.com",   "UX designer passionate about accessible interfaces."),
    ("David Park",       "dpark92",       "david.park@example.com",   "DevOps engineer. Kubernetes enthusiast."),
    ("Emma Wilson",      "emmaw",         "emma.wilson@example.com",  "Frontend developer. React and TypeScript all the way."),
    ("Frank Nguyen",     "frankn",        "frank.nguyen@example.com", "Backend dev. I like databases and long walks on the beach."),
    ("Grace Lee",        "graceful_dev",  "grace.lee@example.com",    "Mobile developer. iOS and Android."),
    ("Henry Brown",      "hbrown",        "henry.brown@example.com",  "Tech writer and open source contributor."),
    ("Isabel Torres",    "isabeldev",     "isabel.torres@example.com","Machine learning engineer. Python and PyTorch."),
    ("James Kim",        "jkim_codes",    "james.kim@example.com",    "Software architect. Building scalable systems."),
    ("Karen White",      "karen_w",       "karen.white@example.com",  "Travel blogger and photographer."),
    ("Leo Rivera",       "leorivera",     "leo.rivera@example.com",   "Chef and food blogger. Sharing recipes and kitchen tips."),
    ("Mia Scott",        "mia_scott",     "mia.scott@example.com",    "Fitness coach. Helping people reach their goals."),
    ("Noah Davis",       "ndavis",        "noah.davis@example.com",   "Writer and content creator. Stories about tech and life."),
    ("Olivia Thompson",  "oliviat",       "olivia.t@example.com",     "Designer. Coffee, sketches, and pixels."),
    ("Paul Anderson",    "pauldev",       "paul.anderson@example.com","Cloud engineer. AWS and GCP certified."),
    ("Quinn Taylor",     "qt_codes",      "quinn.taylor@example.com", "Security researcher and CTF enthusiast."),
    ("Rachel Moore",     "rachelm",       "rachel.moore@example.com", "Product manager. Turning ideas into products."),
    ("Sam Harris",       "samh",          "sam.harris@example.com",   "Musician and software engineer. Best of both worlds."),
    ("Tina Jackson",     "tinaj",         "tina.jackson@example.com", "Graphic designer and illustrator."),
    ("Uma Patel",        "umapatel",      "uma.patel@example.com",    "Data scientist. R and Python enthusiast."),
    ("Victor Reyes",     "victorm",       "victor.reyes@example.com", "Startup founder. Building the future one line at a time."),
    ("Wendy Clark",      "wendyc",        "wendy.clark@example.com",  "Health blogger. Nutrition and wellness tips."),
    ("Xander Hughes",    "xhughes",       "xander.hughes@example.com","Game developer. Unity and Unreal."),
    ("Yasmin Flores",    "yasminf",       "yasmin.flores@example.com","Digital nomad and travel writer."),
    ("Zach Mitchell",    "zachm",         "zach.mitchell@example.com","Open source enthusiast and Linux fan."),
    ("Anna Bell",        "annabell",      "anna.bell@example.com",    "Photographer. Landscapes and street photography."),
    ("Brian Foster",     "bfoster",       "brian.foster@example.com", "Science communicator and amateur astronomer."),
    ("Chloe Reed",       "chloer",        "chloe.reed@example.com",   "Artist and art history student."),
    ("Derek Stone",      "derekstone",    "derek.stone@example.com",  "Career coach helping developers grow professionally."),
]

# ── Tags ──────────────────────────────────────────────────────────────────────

TAGS = [
    "python", "javascript", "webdev", "design", "travel",
    "food", "fitness", "productivity", "photography", "music",
    "gaming", "science", "health", "art", "career",
]

# ── Posts ─────────────────────────────────────────────────────────────────────
# Each entry: title, body, list of tag names (1–4 tags from TAGS above).
# Several bodies exceed 250 characters to test Show more / Show less.

POSTS = [
    # python
    {
        "title": "Getting started with Python virtual environments",
        "body": "If you're new to Python, virtual environments can seem confusing at first. But once you understand them, you'll never go back to installing packages globally. A virtual environment is an isolated Python installation where you can install packages without affecting the rest of your system. Create one with `python -m venv venv`, activate it, and you're good to go. Every project should have its own environment.",
        "tags": ["python", "productivity"],
    },
    {
        "title": "Why Python type hints changed how I write code",
        "body": "I resisted type hints for years. Python is dynamically typed — that's part of the charm, right? But after working on a large codebase where I couldn't figure out what a function was supposed to receive or return, I gave them a serious try. Now I add type hints to everything. My editor catches bugs before I even run the code, and my teammates understand my functions without reading the docs.",
        "tags": ["python"],
    },
    {
        "title": "5 Python libraries you should know",
        "body": "Rich for beautiful terminal output, httpx for async HTTP requests, pydantic for data validation, loguru for logging, and typer for CLI apps. These five libraries have made my Python projects cleaner and faster to build.",
        "tags": ["python", "webdev"],
    },
    {
        "title": "Python dataclasses are underrated",
        "body": "Dataclasses were introduced in Python 3.7 and I still see developers using plain classes or namedtuples where a dataclass would be cleaner. They give you __init__, __repr__, and __eq__ for free, and with @dataclass(frozen=True) you get immutability too. If you're not using them, start today.",
        "tags": ["python"],
    },
    {
        "title": "Debugging Python with pdb",
        "body": "Set a breakpoint anywhere with breakpoint() (Python 3.7+). Step through code with n, inspect variables with p, and continue with c. Once you learn a few pdb commands, print debugging feels archaic.",
        "tags": ["python", "productivity"],
    },
    {
        "title": "Async Python with asyncio — a beginner's intro",
        "body": "Async programming in Python can be intimidating, but the core idea is simple: instead of waiting for slow operations like network requests to finish, you let Python run other things in the meantime. Start with async def and await, and build from there. The asyncio library handles the event loop for you.",
        "tags": ["python", "webdev"],
    },
    {
        "title": "Writing clean Python: lessons from the Zen of Python",
        "body": "Run `import this` in any Python interpreter and read those 19 aphorisms. Beautiful is better than ugly. Explicit is better than implicit. Simple is better than complex. These aren't just quotes — they're a philosophy that should guide every function you write. I re-read them every few months.",
        "tags": ["python"],
    },
    # javascript
    {
        "title": "Understanding JavaScript closures",
        "body": "A closure is when an inner function remembers the variables from its outer function, even after the outer function has returned. This sounds abstract until you see it in action. Closures power everything from event handlers to module patterns. If you've ever used a function inside another function, you've already used a closure without knowing it.",
        "tags": ["javascript"],
    },
    {
        "title": "Why I love the optional chaining operator",
        "body": "Before optional chaining (?.), checking deeply nested properties required verbose guard checks: if (user && user.address && user.address.city). Now you just write user?.address?.city and get undefined instead of a TypeError if any part is null. Small feature, huge quality-of-life improvement.",
        "tags": ["javascript"],
    },
    {
        "title": "Event delegation: handle a thousand clicks with one listener",
        "body": "Instead of attaching click listeners to every list item, attach one listener to the parent and check event.target. This works because events bubble up the DOM. It's more performant, and it automatically handles dynamically added elements. Once you know this pattern, you'll use it everywhere.",
        "tags": ["javascript", "webdev"],
    },
    {
        "title": "Fetch API basics",
        "body": "fetch('/api/data').then(res => res.json()).then(data => console.log(data)). The Fetch API is built into modern browsers and replaces XMLHttpRequest. Combine it with async/await for readable async code.",
        "tags": ["javascript", "webdev"],
    },
    {
        "title": "Map, filter, and reduce — the functional trio",
        "body": "These three array methods are the building blocks of functional JavaScript. map transforms each element. filter keeps elements that pass a test. reduce accumulates elements into a single value. Master these three and you'll write cleaner, more readable code with fewer loops.",
        "tags": ["javascript"],
    },
    {
        "title": "localStorage vs sessionStorage",
        "body": "Both store key-value pairs in the browser. The difference: localStorage persists across sessions, sessionStorage is cleared when the tab closes. Use localStorage for user preferences, sessionStorage for temporary form state.",
        "tags": ["javascript", "webdev"],
    },
    {
        "title": "Promises explained simply",
        "body": "A Promise is a placeholder for a value that will exist in the future. It can be pending, fulfilled, or rejected. Chain .then() for success and .catch() for errors. Or use async/await for synchronous-looking async code. Once you understand the mental model, the syntax clicks into place.",
        "tags": ["javascript"],
    },
    # webdev
    {
        "title": "CSS Grid vs Flexbox: when to use which",
        "body": "Use Flexbox for one-dimensional layouts — a row or a column. Use Grid for two-dimensional layouts — rows AND columns at the same time. In practice, you'll use both: Grid for the overall page layout, Flexbox for components inside grid cells. They complement each other perfectly and solve different problems.",
        "tags": ["webdev", "design"],
    },
    {
        "title": "HTTP status codes every developer should know",
        "body": "200 OK, 201 Created, 204 No Content, 301 Moved Permanently, 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 422 Unprocessable Entity, 500 Internal Server Error. Know these and you'll debug APIs in half the time.",
        "tags": ["webdev"],
    },
    {
        "title": "What is REST and why does it matter",
        "body": "REST stands for Representational State Transfer. Key principles: use HTTP verbs correctly (GET to read, POST to create, PUT to update, DELETE to remove), make URLs resource-based (/users/1 not /getUser?id=1), and return appropriate status codes. A well-designed REST API is intuitive to consume.",
        "tags": ["webdev"],
    },
    {
        "title": "Web accessibility basics everyone should know",
        "body": "Add alt text to images. Use semantic HTML elements like nav, main, and button instead of divs for everything. Ensure keyboard navigation works throughout your page. Check color contrast ratios. Use ARIA labels when semantic HTML isn't enough. Accessibility isn't a feature you add later — it's part of good web development from the start.",
        "tags": ["webdev", "design"],
    },
    {
        "title": "CORS explained in plain English",
        "body": "CORS (Cross-Origin Resource Sharing) controls which websites can make requests to your API. When your frontend on localhost:3000 calls an API on localhost:5000, the browser blocks it unless the server includes the right CORS headers. On the backend, add Access-Control-Allow-Origin to allow specific origins. Flask-CORS makes this trivial.",
        "tags": ["webdev"],
    },
    {
        "title": "Semantic HTML makes the web better",
        "body": "Use header, nav, main, article, section, footer instead of divs for everything. Screen readers understand semantic HTML. Search engines crawl it better. Your CSS selectors become more readable. There's genuinely no reason not to use semantic elements — they're supported everywhere.",
        "tags": ["webdev", "design"],
    },
    {
        "title": "Browser developer tools tips I wish I learned earlier",
        "body": "The Network tab shows every HTTP request your page makes — including failures. The Console logs errors and lets you run JavaScript live. The Elements tab lets you inspect and edit HTML and CSS on the fly. The Performance tab profiles render times. These four tabs will make you a faster debugger.",
        "tags": ["webdev"],
    },
    # design
    {
        "title": "The 60-30-10 color rule",
        "body": "60% of your design should use a dominant color (usually neutral). 30% a secondary color. 10% an accent for calls-to-action and highlights. This formula creates visual balance and guides the eye naturally through the layout. It works for web, print, and interior design alike.",
        "tags": ["design"],
    },
    {
        "title": "White space is not wasted space",
        "body": "New designers feel the urge to fill every pixel. Resist it. White space gives elements room to breathe, reduces cognitive load, improves readability, and makes your design feel professional and intentional. When in doubt, add more padding. Then add a little more.",
        "tags": ["design"],
    },
    {
        "title": "Typography basics for developers",
        "body": "Stick to two fonts — one for headings, one for body text. Ensure sufficient contrast between text and background. Use a type scale with clear hierarchy. Keep line height around 1.5 for body text. These simple rules transform a developer-built UI from functional to polished.",
        "tags": ["design", "webdev"],
    },
    {
        "title": "What is a design system and why your team needs one",
        "body": "A design system is a collection of reusable components, patterns, and guidelines for building consistent UIs — buttons, cards, modals, spacing rules, and color palettes, all documented in one place. It reduces decision fatigue, speeds up development, and ensures visual consistency across every screen in your product.",
        "tags": ["design"],
    },
    {
        "title": "Mobile-first design is not optional anymore",
        "body": "More than half of web traffic is mobile. Design for the smallest screen first, then expand. This forces you to prioritize content and makes the desktop version feel spacious. It also makes responsive CSS far easier to write. Start small, scale up.",
        "tags": ["design", "webdev"],
    },
    {
        "title": "Figma shortcuts that changed my workflow",
        "body": "F to create a frame. R for rectangle. T for text. K to scale proportionally. Hold Alt while dragging to duplicate. Ctrl+G to group. Ctrl+R to rename layers. These shortcuts keep your hands on the keyboard and your creative flow uninterrupted.",
        "tags": ["design", "productivity"],
    },
    # travel
    {
        "title": "A week in Kyoto: what nobody tells you",
        "body": "Everyone tells you to visit Fushimi Inari and Arashiyama. What they don't tell you is to go at 5am. At sunrise, the thousand torii gates are almost empty. The light filters through orange and red and you walk in silence with just the sound of birds. That single hour was worth the entire trip. Don't visit at noon with a tour group.",
        "tags": ["travel", "photography"],
    },
    {
        "title": "How to travel carry-on only for two weeks",
        "body": "Three shirts, two pants, one nicer outfit, and enough socks and underwear. Use compression cubes. Wear your bulkiest items on the plane. Choose shoes that go with everything. A 45L bag fits in every overhead bin. I've done two-week trips to Japan and Europe without checking a bag. The freedom is absolutely worth the discipline.",
        "tags": ["travel", "productivity"],
    },
    {
        "title": "Lisbon on a budget: my favorite finds",
        "body": "Pasteis de Belém for the best custard tarts on earth. Time Out Market for local food. The 28 tram through Alfama. Sunset at Miradouro da Graça with a one-euro beer from a corner shop. Lisbon is one of Europe's most beautiful and most affordable cities. Don't sleep on it.",
        "tags": ["travel", "food"],
    },
    {
        "title": "Why slow travel changed my perspective",
        "body": "I used to sprint through cities — seven countries in ten days. Now I stay somewhere for at least a week. I find a local grocery store. I walk without a destination. I eat where there are no translated menus. Slow travel is more expensive per day but far richer per experience. You actually absorb a place instead of just checking it off.",
        "tags": ["travel"],
    },
    {
        "title": "The best train journeys in Europe",
        "body": "The Glacier Express in Switzerland. The Bernina Express through the Alps. The Cinque Terre coastal train. Interrail from Vienna to Krakow. European rail is underrated by travelers who default to budget flights. The scenery is stunning, you arrive in city centers, and there is no security theater.",
        "tags": ["travel"],
    },
    {
        "title": "Solo travel: what I learned after 10 countries alone",
        "body": "You become genuinely comfortable with your own company. You talk to strangers you'd never approach with friends. You make every decision yourself — where to eat, when to sleep, whether to stay an extra day. Solo travel is a crash course in self-reliance and I recommend it to everyone at least once.",
        "tags": ["travel"],
    },
    {
        "title": "Photographing street food markets in Southeast Asia",
        "body": "The night markets in Chiang Mai, Penang, and Hanoi are a photographer's paradise. Low light, vibrant colors, smoke, and constant motion — every frame tells a story. I shoot at dusk when golden hour light mixes with neon signs. Get close, ask permission with a smile, and always eat what you photograph.",
        "tags": ["travel", "photography", "food"],
    },
    # food
    {
        "title": "The perfect weeknight pasta: cacio e pepe",
        "body": "Two ingredients: pecorino romano and black pepper. The trick is the pasta water — starchy, not watery. Toast the pepper in a dry pan, add starchy pasta water, then add cheese off the heat and toss constantly. The fat emulsifies into a creamy sauce with no cream. It sounds simple because it is, but it takes practice to nail the texture.",
        "tags": ["food"],
    },
    {
        "title": "Why mise en place changed how I cook",
        "body": "Mise en place — French for everything in its place — means prepping all your ingredients before you start cooking. Chop your vegetables, measure your spices, have everything in small bowls within reach. You cook more calmly, make fewer mistakes, and actually enjoy the process instead of scrambling.",
        "tags": ["food", "productivity"],
    },
    {
        "title": "Making sourdough bread: my experience after 6 months",
        "body": "My first three loaves were dense, gummy disasters. Months four and five produced edible results. Month six: I finally got an open crumb and a shattering crust. Sourdough teaches patience. You learn to read your starter's behavior, adjust hydration, and trust the process. It's part science, part intuition, and deeply satisfying.",
        "tags": ["food"],
    },
    {
        "title": "5 condiments that transform simple meals",
        "body": "Gochujang (Korean fermented chili paste), fish sauce, good extra-virgin olive oil, aged balsamic, and miso paste. These five pantry staples add depth and umami to almost anything. A spoonful of miso in scrambled eggs. Fish sauce in pasta. Gochujang on roasted vegetables. Keep them stocked.",
        "tags": ["food"],
    },
    {
        "title": "My simple formula for weekly meal prep",
        "body": "Every Sunday: roast a sheet pan of vegetables, cook a grain (rice or quinoa), and prepare a protein. Store separately. Mix and match throughout the week. Change the sauce to change the flavor profile — same ingredients, different meals. Takes 90 minutes and saves hours of weeknight decision fatigue.",
        "tags": ["food", "health", "productivity"],
    },
    {
        "title": "The coffee beans that changed my mornings",
        "body": "I switched from pre-ground supermarket coffee to freshly roasted single-origin beans from a local roaster. The difference was staggering. Ethiopian Yirgacheffe has natural berry and floral notes. Colombian Huila is smooth with a chocolate finish. A decent grinder and a pour-over setup make mornings genuinely enjoyable.",
        "tags": ["food"],
    },
    {
        "title": "Learning to make ramen from scratch",
        "body": "Real tonkotsu broth requires 18 hours of pork bones simmering at a rolling boil. The collagen dissolves and the broth turns milky white and deeply savory. The noodles need alkaline water (use baked baking soda). The tare gives the base its salt and character. It's an all-day project. The result is restaurant quality and completely worth it.",
        "tags": ["food"],
    },
    # fitness
    {
        "title": "Why consistency beats intensity in fitness",
        "body": "A 30-minute workout every day beats a 2-hour killer session once a week. Consistency builds habits, intensity builds burnout. I've watched dozens of people start with brutal programs in January and quit by February. Start easier than you think you need to. Show up every single day. The intensity will come later when the habit is set.",
        "tags": ["fitness"],
    },
    {
        "title": "The 3 exercises that changed my fitness",
        "body": "Deadlifts for posterior chain strength. Pull-ups for upper body and grip. Turkish get-ups for total-body coordination and stability. These three movements teach your body to move as an integrated unit. If you're short on time and want maximum return, these three cover almost everything.",
        "tags": ["fitness"],
    },
    {
        "title": "Zone 2 cardio: the boring workout you actually need",
        "body": "Zone 2 is 60-70% of your max heart rate — a pace where you can hold a conversation but feel mildly breathless. It builds aerobic base, improves fat oxidation, and speeds recovery between harder sessions. Most people ignore it because it feels too easy. Three 45-minute sessions per week will transform your endurance over months.",
        "tags": ["fitness", "health"],
    },
    {
        "title": "How I stayed consistent with workouts for 2 years",
        "body": "I stopped optimizing and started simplifying. Same time every morning, same short routine, no decisions required. I also stopped tracking results for the first 90 days — just showed up. When I finally looked back, the improvement was dramatic. Habits don't require motivation once they're established. They just require repetition.",
        "tags": ["fitness", "productivity"],
    },
    {
        "title": "Mobility work: the missing piece in most routines",
        "body": "Strength without mobility is fragile. I added 10 minutes of hip mobility work, thoracic spine rotations, and shoulder opening after every session. Within a month, my squat depth improved, my overhead press felt less strained, and the nagging lower back ache I'd had for years disappeared completely.",
        "tags": ["fitness", "health"],
    },
    {
        "title": "Running your first 5K: a realistic plan",
        "body": "Start with run-walk intervals. Week 1: walk 4 minutes, run 1 minute. Week 3: walk 2 minutes, run 3 minutes. By week 8, most people can run the full 5K. The run-walk method works because it builds aerobic capacity without overloading your joints. Ignore pace entirely at the start — just finish.",
        "tags": ["fitness"],
    },
    {
        "title": "Why sleep is your best performance enhancer",
        "body": "You can optimize your nutrition, training volume, and supplements endlessly — but if you're sleeping 5 hours a night, you're leaving most of your gains on the table. Muscle repairs during sleep. Growth hormone peaks during deep sleep. Reaction time, mood, and strength all degrade measurably with accumulated sleep debt.",
        "tags": ["fitness", "health"],
    },
    # productivity
    {
        "title": "The one thing that doubled my focus",
        "body": "I put my phone in another room during deep work. Not silent. Not face down. Another room entirely. Research shows the mere presence of a phone on a desk reduces cognitive capacity, even when it's off. Out of sight truly means out of mind. My focused work sessions went from 40 minutes to nearly 2 hours.",
        "tags": ["productivity"],
    },
    {
        "title": "Time blocking changed how I work",
        "body": "Instead of a to-do list, I schedule specific tasks into specific calendar blocks. 9-11am: deep work. 11-11:30am: email. 2-4pm: meetings. Every task has a home. When the block ends, I move on. It forces realistic planning and eliminates the anxiety of an endless open-ended to-do list that never shrinks.",
        "tags": ["productivity"],
    },
    {
        "title": "The 2-minute rule",
        "body": "If something takes less than 2 minutes, do it immediately. Don't write it on a list. Don't schedule it. Just do it. This comes from David Allen's Getting Things Done. It prevents small tasks from clogging your inbox and mental working memory throughout the day.",
        "tags": ["productivity"],
    },
    {
        "title": "Saying no is a productivity skill",
        "body": "Every yes to something is a no to something else. Before I say yes, I now ask: does this clearly align with my actual priorities this week? If the answer isn't a definite yes, it's a no. This is genuinely hard at first. It feels rude. But three months in, I have more focused time, less stress, and higher-quality output.",
        "tags": ["productivity", "career"],
    },
    {
        "title": "My note-taking system that actually works",
        "body": "One folder per project, one file per topic, plain Markdown, no tags, no backlinks. I just search. The simpler the system, the more you actually use it. I've used Notion, Obsidian, Roam, and Bear. I always come back to simple folders and files. The tools are not the problem.",
        "tags": ["productivity"],
    },
    {
        "title": "Deep work vs shallow work",
        "body": "Cal Newport's distinction changed how I think about my days. Deep work is cognitively demanding, hard to replicate, and creates real value. Shallow work is logistical, easy to interrupt, and produces little lasting output. Most people spend 80% of their day on shallow work and wonder why they feel busy but unproductive.",
        "tags": ["productivity", "career"],
    },
    {
        "title": "Weekly reviews: 20 minutes that changed my year",
        "body": "Every Friday I spend 20 minutes reviewing the week. What did I complete? What's still open? What derailed me? What are next week's top three priorities? This simple habit has helped me catch dropped balls, spot patterns in my own behavior, and feel genuinely in control of my work.",
        "tags": ["productivity"],
    },
    # photography
    {
        "title": "The golden hour: why photographers obsess over it",
        "body": "The hour after sunrise and the hour before sunset produce soft, warm, directional light that flatters almost any subject. Shadows are long and textured. Colors are rich and warm. Harsh midday sun is flat and unflattering. If you can only shoot once a day, shoot at golden hour and you'll get images that look professional almost by default.",
        "tags": ["photography"],
    },
    {
        "title": "Composition basics: the rule of thirds",
        "body": "Divide your frame into a 3x3 grid. Place your subject at one of the four intersection points instead of dead center. This creates natural visual tension and balance. Most cameras and phones have a grid overlay — enable it and use it until placing subjects off-center becomes instinct.",
        "tags": ["photography"],
    },
    {
        "title": "RAW vs JPEG: which should you shoot",
        "body": "Shoot RAW if you edit your photos. RAW files retain all the data the sensor captured, giving you maximum control in post-processing. JPEG files are compressed and processed in-camera, leaving little room for correction. The tradeoff is file size. For anything serious — or anything you care about — shoot RAW.",
        "tags": ["photography"],
    },
    {
        "title": "Street photography: getting comfortable shooting strangers",
        "body": "Most people don't mind being photographed if you make eye contact and smile first. In many cases, candid shots from a respectful distance are completely acceptable. Shoot from the hip to be less intrusive. The biggest barrier is psychological, not legal. The more you shoot, the more natural it feels.",
        "tags": ["photography", "travel"],
    },
    {
        "title": "Five editing mistakes beginners make",
        "body": "Over-saturating colors. Blowing out highlights. Over-sharpening. Applying the same preset to every photo regardless of mood. And assuming you'll fix it in post — good editing enhances what's there, not transforms it into something it isn't. The best edit is almost invisible.",
        "tags": ["photography"],
    },
    {
        "title": "Night photography tips for beginners",
        "body": "Use a tripod — handheld at night almost always results in blur. Set ISO as low as possible to minimize noise. Use a wide aperture if you have it. Experiment with shutter speed for light trails from passing cars. A 10-second exposure on a busy road is almost always dramatic and interesting.",
        "tags": ["photography"],
    },
    # music
    {
        "title": "Learning music theory as an adult: where to start",
        "body": "Start with the major scale. Understand intervals. Learn to identify the I, IV, and V chords — they appear in the majority of Western music. Then learn the minor scale. This foundation explains the structure of most songs you've heard your whole life. Theory doesn't replace playing; it explains what you're already hearing.",
        "tags": ["music"],
    },
    {
        "title": "My home recording setup under $300",
        "body": "An Audio-Technica AT2020 condenser microphone, a Focusrite Scarlett Solo interface, GarageBand (free on Mac), and a pair of studio headphones. That's it. Most of what makes recordings sound good is room acoustics and performance technique, not expensive gear. You can make great recordings in a small bedroom.",
        "tags": ["music"],
    },
    {
        "title": "Albums that changed how I listen to music",
        "body": "Kind of Blue by Miles Davis taught me what space and restraint sound like. OK Computer by Radiohead taught me that discomfort can be beautiful. Kendrick Lamar's To Pimp A Butterfly showed me rap as serious literary art. Each of these records expanded what I thought music was capable of being.",
        "tags": ["music", "art"],
    },
    {
        "title": "Building a daily music practice routine",
        "body": "15 minutes every day beats 2 hours once a week without question. Warm up with scales or technical exercises. Spend time on something that challenges you. End with something you already know well. Keep a practice journal. Progress in music is slow and non-linear — tracking it helps you see how far you've actually come.",
        "tags": ["music", "productivity"],
    },
    {
        "title": "Why learning an instrument makes you smarter",
        "body": "Playing an instrument engages both hemispheres of the brain simultaneously. Research consistently links musical training to improvements in working memory, fine motor control, and emotional intelligence. It also teaches a particular kind of patience — the rewards are slow but deep. Pick any instrument and commit to six months.",
        "tags": ["music", "science"],
    },
    {
        "title": "How lo-fi hip hop became the internet's study music",
        "body": "Slow BPMs, warm vinyl crackle, jazz-sampled chords, no lyrics — lo-fi hip hop creates a calm soundscape that aids focus without demanding attention. The genre exploded on YouTube streams in the late 2010s. There's real science behind why repetitive, low-stimulation music helps concentration: it occupies just enough of the brain to suppress distraction.",
        "tags": ["music", "productivity"],
    },
    # gaming
    {
        "title": "Why Hollow Knight is a masterpiece of game design",
        "body": "Every corner of Hallownest is handcrafted with purpose. The difficulty respects the player's intelligence. The soundtrack by Christopher Larkin is some of the finest game music I've ever heard. And the lore is told entirely through environment and item descriptions — never intrusive, always rewarding for curious players. A $15 indie game with more craft than most AAA titles.",
        "tags": ["gaming", "art"],
    },
    {
        "title": "Getting started with competitive gaming",
        "body": "Start at the bottom of ranked. Lose a lot. Watch your own replays and identify your most common mistakes. Fix one thing at a time, not everything at once. Don't blame teammates. Track your win rate over 100 games, not 10. Consistency and mental composure matter more than raw mechanics at most skill levels.",
        "tags": ["gaming"],
    },
    {
        "title": "Open world fatigue: why bigger isn't better",
        "body": "Open world games have gotten larger. And emptier. I started three major open world games this year and dropped all three within 10 hours. The maps were enormous. The content felt like checklists. What I wanted was density — interesting things per square kilometer — not sheer scale. Give me a small world packed with meaning over a vast empty one.",
        "tags": ["gaming"],
    },
    {
        "title": "Retro gaming: why old games still hold up",
        "body": "Chrono Trigger. Super Metroid. Castlevania: Symphony of the Night. These games were built under severe hardware constraints that forced creative decisions. Every pixel was intentional. Modern games could learn from this. Some of the best design choices in game history came from having no space to waste.",
        "tags": ["gaming", "art"],
    },
    {
        "title": "Playing games with my kids: what I learned",
        "body": "Cooperative games teach collaboration better than any structured activity I've tried. We played Overcooked, Minecraft, and Pokémon together. They communicated, problem-solved, and showed patience with each other in ways that genuinely surprised me. Games aren't just entertainment — they're social spaces with real lessons embedded in the mechanics.",
        "tags": ["gaming"],
    },
    {
        "title": "The psychology behind gacha games",
        "body": "Variable reward schedules are among the most powerful behavioral conditioning mechanisms known. Gacha games exploit this deliberately. Understanding the psychology doesn't make you immune, but it helps. Set firm spending limits before you play, not after you've already pulled and lost. The system is designed to make you feel one more pull away.",
        "tags": ["gaming", "science"],
    },
    # science
    {
        "title": "The James Webb Space Telescope changed how I see the universe",
        "body": "The deep field images from JWST show thousands of galaxies in a patch of sky the size of a grain of sand held at arm's length. Each galaxy contains hundreds of billions of stars. Some are 13 billion light-years away — we're seeing them as they existed when the universe was less than a billion years old. That image should be required viewing for every human being alive.",
        "tags": ["science"],
    },
    {
        "title": "How mRNA vaccines work",
        "body": "mRNA vaccines don't alter your DNA. They deliver a temporary instruction to your cells to produce a specific protein — in COVID-19 vaccines, the spike protein. Your immune system learns to recognize and fight it. The mRNA breaks down within days. The immune memory remains. It's elegant, fast, and adaptable biology that had been in development for decades before 2020.",
        "tags": ["science", "health"],
    },
    {
        "title": "The science of sleep — what's actually happening at night",
        "body": "During deep sleep, the glymphatic system flushes cerebrospinal fluid through the brain, clearing metabolic waste including amyloid plaques linked to Alzheimer's. During REM sleep, the brain consolidates memories and processes emotional experiences. Sleep isn't passive rest. It's active maintenance of every system in your body.",
        "tags": ["science", "health"],
    },
    {
        "title": "Fermentation: the science behind your favorite foods",
        "body": "Bread, beer, cheese, yogurt, kimchi, miso, soy sauce — all products of fermentation. Microorganisms convert sugars and starches into acids, gases, and alcohols. The process preserves food, creates complex layered flavors, and in the case of fermented vegetables, produces beneficial microbes. One of humanity's oldest technologies is also one of its most delicious.",
        "tags": ["science", "food"],
    },
    {
        "title": "Quantum entanglement explained for non-physicists",
        "body": "When two particles become entangled, measuring one instantly influences the state of the other — regardless of the distance between them. This seems to violate the speed of light. It doesn't, because no usable information is transmitted. But it does reveal that the universe has correlations that no classical model can explain. Einstein called it spooky action at a distance. He was wrong to dismiss it.",
        "tags": ["science"],
    },
    {
        "title": "Why reading science news requires healthy skepticism",
        "body": "One study suggesting X becomes a headline declaring scientists prove X. Relative risk gets reported as absolute risk. Sample sizes of 40 are treated as definitive. p-values are misunderstood by journalists and sometimes by researchers. Science is probabilistic and self-correcting. Headlines are neither. Learn to find the original paper before changing your behavior based on a news article.",
        "tags": ["science"],
    },
    # health
    {
        "title": "Hydration: are you actually drinking enough water",
        "body": "Most adults need around 2-3 liters of water daily, including from food. Signs of chronic underhydration include afternoon headaches, difficulty concentrating, dark urine, and fatigue that gets mistaken for sleep deprivation. The fix is simple, free, and accessible. A large glass of water with every meal is a solid foundation.",
        "tags": ["health"],
    },
    {
        "title": "Why walking is the most underrated exercise",
        "body": "30 minutes of walking daily measurably lowers all-cause mortality. It improves mood through BDNF release. It reduces cardiovascular disease risk. It doesn't spike cortisol the way high-intensity training does. It requires zero equipment and can be done anywhere. The barriers to starting are essentially zero.",
        "tags": ["health", "fitness"],
    },
    {
        "title": "Reducing screen time: what worked for me",
        "body": "I deleted social media apps from my phone entirely. Not logged out — deleted. I kept the browser versions accessible from my desktop only. The added friction was sufficient: my daily screen time dropped by nearly two hours in the first week. I used that time to read. I sleep better. I'm less anxious. I don't miss the apps.",
        "tags": ["health", "productivity"],
    },
    {
        "title": "Sunscreen is the best anti-aging product",
        "body": "UV radiation is the primary driver of visible skin aging — wrinkles, dark spots, loss of elasticity. A broad-spectrum SPF 30+ sunscreen applied every morning, even on cloudy days, prevents most of this damage. It also dramatically reduces skin cancer risk. No moisturizer, serum, or supplement comes close to the evidence base for daily sunscreen.",
        "tags": ["health"],
    },
    {
        "title": "How I fixed my posture working from home",
        "body": "Raise your monitor to eye level so you're not looking down. Move your keyboard so your elbows rest at 90 degrees. Use a lumbar support cushion. Stand up and walk for 5 minutes every 45 minutes. Do 30-second dead hangs from a pull-up bar daily. These five changes eliminated the shoulder and neck pain I'd had for two years of remote work.",
        "tags": ["health", "fitness"],
    },
    {
        "title": "Digital detox weekend: what I discovered",
        "body": "I went one full weekend without my phone — 48 hours. The first morning was genuinely uncomfortable, like reaching for something that wasn't there. By Saturday afternoon I was deeply present. I cooked a proper meal, read 150 pages, took a long walk without headphones, and had a real conversation with a friend. I felt rested in a way I hadn't experienced in months.",
        "tags": ["health"],
    },
    {
        "title": "The gut microbiome: what we actually know",
        "body": "The microbiome — trillions of bacteria and other microorganisms in your digestive system — influences immunity, mood, and metabolism. What we know: diversity is generally positive. Dietary fiber feeds beneficial bacteria. Antibiotics disrupt the ecosystem. What we don't know yet: most commercial microbiome products are premature. The science is early. Be skeptical of any supplement making strong claims.",
        "tags": ["health", "science"],
    },
    # art
    {
        "title": "Sketching daily: what a year of practice taught me",
        "body": "I drew something every day for 365 days. Some days it was a 2-minute sketch on a Post-it note. Some days it was a 2-hour study from a reference photo. At day 365, I looked back at day 1. The improvement was so dramatic I barely recognized the early work as mine. Daily practice compounds faster than any technique course or tutorial ever could.",
        "tags": ["art"],
    },
    {
        "title": "Why copying masters is the fastest way to learn drawing",
        "body": "Copying isn't cheating. Every serious art school curriculum includes copying from master artists. When you copy Rembrandt's use of shadow, you start to understand his decision-making. When you copy Klimt's decorative patterns, you internalize rhythm. You're not stealing style — you're learning through doing, which is the oldest form of education.",
        "tags": ["art"],
    },
    {
        "title": "Watercolor basics for absolute beginners",
        "body": "Start with wet-on-wet technique (wetting the paper before applying paint) for soft edges and washes. Use wet-on-dry for crisp lines and detail. The hardest lesson to internalize: watercolor always dries significantly lighter than it looks when wet. Don't try to fix a wet mistake — let it dry first, then assess. Transparency and layering are where this medium's beauty lives.",
        "tags": ["art"],
    },
    {
        "title": "The role of constraints in creative work",
        "body": "A blank canvas is paralyzing. A 6-color palette, a 4-hour time limit, and an A4 sheet is energizing. Constraints eliminate infinite choice and force creative problem-solving. Poets use formal constraints — sonnets, haiku — to channel language into precision. Give yourself a rule and start. The constraint is not a limitation; it's a starting point.",
        "tags": ["art", "productivity"],
    },
    {
        "title": "My favorite art museums outside the obvious list",
        "body": "The Moderna Museet in Stockholm for its permanent collection of 20th-century masters. The Fondation Maeght in Saint-Paul-de-Vence, built into the landscape. The Yayoi Kusama Museum in Tokyo — intimate and overwhelming. The Hirshhorn in Washington DC for contemporary sculpture. These four changed how I think about art more than any Paris or New York institution.",
        "tags": ["art", "travel"],
    },
    {
        "title": "Digital art tools I've actually stuck with",
        "body": "Procreate on iPad for sketching and illustration. Affinity Designer for vector work. Adobe Fresco when I want more painterly brushwork. I spent years switching tools thinking a better brush would fix my art. It never did. The tools are not the constraint. The mileage is. Pick one application and stay with it for at least a year before switching.",
        "tags": ["art"],
    },
    # career
    {
        "title": "How to ask for a raise effectively",
        "body": "Come to the conversation with market data from Glassdoor, LinkedIn Salary, or Levels.fyi. Quantify your impact: revenue generated, costs reduced, projects shipped on time. Schedule a dedicated meeting — not a hallway mention. Be direct: I'd like to discuss a salary adjustment to X. Don't make it emotional. Make it a business case. Most people who ask correctly get a raise within six months.",
        "tags": ["career"],
    },
    {
        "title": "Why your portfolio matters more than your resume",
        "body": "A resume tells employers what you say you can do. A portfolio shows them evidence. A GitHub profile with real projects, a technical blog, a design portfolio with case studies — these let your work speak before you ever get on a call. I've hired developers whose resumes were thin but whose code was clean, their commits consistent, and their writing clear.",
        "tags": ["career", "webdev"],
    },
    {
        "title": "The 1-on-1 meeting template that improved my relationship with my manager",
        "body": "I share three things before each 1-on-1: what I accomplished since last time, what blockers I'm currently facing, and one longer-term question or concern. My manager comes prepared. The meetings became shorter and more useful. 1-on-1s without structure drift into status updates. Structure makes them actual coaching conversations.",
        "tags": ["career", "productivity"],
    },
    {
        "title": "Learning in public changed my career",
        "body": "I started writing about what I was learning — blog posts, short LinkedIn updates, nothing polished. Just notes from the process. Within a year I had job offers from companies I respected, speaking invitations to small conferences, and a network of people working on similar problems. The internet rewards sharing, even imperfect sharing, in ways that internal effort never can.",
        "tags": ["career"],
    },
    {
        "title": "How to recover from a bad code review",
        "body": "Don't take it personally — most code review feedback is about the code, not about you. Read every comment carefully and ask clarifying questions if something is unclear. Implement the feedback. Thank the reviewer. After the PR merges, reflect on whether the concerns were valid. Most good code review is a gift. Treat it that way.",
        "tags": ["career", "webdev"],
    },
    {
        "title": "The importance of a second income as a developer",
        "body": "Freelancing, consulting, open source sponsorships, side projects, technical writing, online courses — developers have more paths to income diversification than most professions. A single income stream is a single point of failure. Two means options. Three means genuine negotiating power in your primary job. Start small: one freelance client or one published article.",
        "tags": ["career"],
    },
    {
        "title": "Mentorship: how to find one and how to be one",
        "body": "Finding a mentor: be specific about what you need. 'Can I pick your brain?' gets ignored. 'I'm working on X and stuck on Y — could we talk for 20 minutes?' gets responses. Being a mentor: show up consistently. Ask more questions than you answer. The best mentors hold up a mirror rather than a manual. They help you see what you already know.",
        "tags": ["career"],
    },
]


# ── Main ──────────────────────────────────────────────────────────────────────

def seed():
    print("Connecting to database...")
    conn = get_db_connection()
    cursor = conn.cursor()

    # ── Insert users ──────────────────────────────────────────────────────────
    print(f"\nInserting {len(USERS)} users...")
    user_ids = []
    for name, username, email, bio in USERS:
        cursor.execute(
            "SELECT id FROM users WHERE username = %s OR email = %s",
            (username, email),
        )
        existing = cursor.fetchone()
        if existing:
            print(f"  Skipping '{username}' (already exists)")
            user_ids.append(existing[0])
        else:
            avatar = f"{DICEBEAR_URL}?seed={username}"
            cursor.execute(
                "INSERT INTO users (name, username, email, bio, avatar)"
                " VALUES (%s, %s, %s, %s, %s)",
                (name, username, email, bio, avatar),
            )
            user_ids.append(cursor.lastrowid)
            print(f"  Inserted '{username}'")
    conn.commit()

    # ── Insert tags ───────────────────────────────────────────────────────────
    print(f"\nInserting {len(TAGS)} tags...")
    for tag in TAGS:
        cursor.execute("INSERT IGNORE INTO tags (name) VALUES (%s)", (tag,))
    conn.commit()

    # Build a name → id map for the tags we care about
    placeholders = ", ".join(["%s"] * len(TAGS))
    cursor.execute(
        f"SELECT id, name FROM tags WHERE name IN ({placeholders})", TAGS
    )
    tag_map = {row[1]: row[0] for row in cursor.fetchall()}
    print(f"  {len(tag_map)} tags ready.")

    # ── Insert posts ──────────────────────────────────────────────────────────
    cursor.execute("SELECT COUNT(*) FROM posts")
    existing_count = cursor.fetchone()[0]

    if existing_count >= 99:
        print(
            f"\nDatabase already has {existing_count} posts — skipping post insertion."
        )
        print(
            "  To re-seed, run in MySQL:\n"
            "    DELETE FROM posts_tags; DELETE FROM posts;\n"
            "  Then run this script again."
        )
    else:
        print(f"\nInserting {len(POSTS)} posts (database has {existing_count} posts)...")
        base_date = datetime.now()

        for post in POSTS:
            days_ago    = random.randint(0, 180)
            minutes_ago = random.randint(0, 1439)
            created_at  = base_date - timedelta(days=days_ago, minutes=minutes_ago)
            author_id   = random.choice(user_ids)

            cursor.execute(
                "INSERT INTO posts (author_id, title, body, created_at)"
                " VALUES (%s, %s, %s, %s)",
                (author_id, post["title"], post["body"], created_at),
            )
            post_id = cursor.lastrowid

            for tag_name in post["tags"]:
                if tag_name in tag_map:
                    cursor.execute(
                        "INSERT IGNORE INTO posts_tags (post_id, tag_id)"
                        " VALUES (%s, %s)",
                        (post_id, tag_map[tag_name]),
                    )

        conn.commit()
        print(f"  Inserted {len(POSTS)} posts with tags.")

    cursor.close()
    conn.close()
    print("\nDone! Start the app with: python app.py")


if __name__ == "__main__":
    seed()
