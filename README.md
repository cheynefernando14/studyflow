StudyFlow — Student Study Planner

Video Demo: https://youtu.be/TmHAiQ-QDEw

Description:
StudyFlow is a web-based study planner designed to help students organize their schoolwork and manage their available study time.
The idea for StudyFlow came from my experience as a student. I wanted a study planner that could help me keep track of assignments and exams, decide what I should work on first, and still leave enough time for other activities and free time. I wanted something that could help me study more smoothly instead of feeling like I had too much work to manage.
Users can create an account and log in to their personal StudyFlow account. They can add their subjects and create tasks for their schoolwork. When adding a task, the user can enter the task title, select a subject, estimate how many hours the task will take, and choose its due date.
The Tasks page allows users to see the work they still need to complete. Tasks can also be marked as completed so users can keep track of their progress.
One of the main features of StudyFlow is the study schedule. The user enters how much time they have available for studying, and StudyFlow suggests tasks that fit within that amount of time. The application mainly looks at due dates when deciding which tasks should be suggested. This helps students focus on work that needs to be completed sooner while making sure the schedule does not go over the amount of study time they have available.


Technologies Used
StudyFlow uses:
- Python and Flask for the backend and application logic
- SQLite for storing users, subjects, and tasks
- HTML and Jinja for the webpage structure
- CSS for styling
- Bootstrap for responsive layouts and components
- JavaScript for interactive features


Database
The database stores information about users, subjects, and tasks. Each user has their own subjects and tasks. Tasks contain information such as the task title, subject, estimated time, due date, and completion status.
The application makes sure that users can only access their own information.

Scheduling
The scheduling feature is designed to be simple and practical. The user enters the amount of time they have available to study. StudyFlow then looks through their incomplete tasks and selects tasks that can fit within that available time.
Tasks with earlier due dates are considered first. This allows students to focus on work that needs to be completed sooner without being given more study time than they actually have available.

Design Choices
I wanted StudyFlow to have a simple and clean design so that students can easily understand where everything is. I changed the frontend to use a more minimalist design with a dark theme and Bootstrap components.
For example, the Add Task page uses a centered card with clearly separated fields for the task title, subject, estimated hours, and due date. The buttons and form fields are designed to make adding a task straightforward.
Bootstrap also helps with the page layout and makes the application responsive on different screen sizes.

Challenges and Learning Experience
One of my biggest challenges was deciding which features to include while keeping the project manageable. I also had to figure out how to connect the frontend, Flask backend, and SQLite database together.
Another challenge was creating the scheduling feature. I had to decide how StudyFlow should choose tasks while making sure it would not schedule more time than the student actually has available.
During development, I also used AI assistance to help me solve some errors and improve parts of the application. Gemini helped me debug a "TemplateNotFound" error and a Python import scope issue. It also helped generate and refine parts of the minimalist CSS and Bootstrap layout. I added comments in the relevant files to show where AI assistance was used.
I still had to understand the code and make sure the changes worked with the rest of my project. Working through these problems helped me better understand how Flask routes, templates, Python code, databases, and frontend design work together.

Acknowledgments / AI Usage
I used Gemini as an AI assistant during development. It was used to help debug a "TemplateNotFound" error, resolve a Python import scope issue, and generate or refine parts of the minimalist CSS and Bootstrap layout. I also used AI assistance for debugging and understanding some Python logic, including parts of the scheduling system.
AI-assisted sections are identified with comments in the relevant files.
