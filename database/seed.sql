-- Sample Seed Data for CampusPulse College Event Registration System
-- Demo Admin:   admin@college.edu / Admin@123
-- Demo Student: aarav.sharma@college.edu / Student@123

USE college_events;

INSERT IGNORE INTO users (id, full_name, email, password_hash, role, student_roll, department) VALUES
  (1, 'Dr. Meera Kulkarni', 'admin@college.edu', 'scrypt:32768:8:1$eMeFcyCfV8Eha0bQ$25ccf17dd57a71d71fcf10ca3434d3838d6d42412e1e46ea8f2aa02721da4c707408d5c29df7fafe32fdefe37ed408b3831030b6a3ff697c35a8e8fae90ac939', 'admin', NULL, 'Student Affairs'),
  (2, 'Aarav Sharma', 'aarav.sharma@college.edu', 'scrypt:32768:8:1$idcIy1SFE5ESIIu9$8e5477999fafa140df99c47b024c1222cc6790b55e8def298c5bb653cf1136aa98eb0e3ac9c99b9446e1c1e27e68ea3b56adb39889d3d2bbbf58ca2bab661e6c', 'student', 'CS2024001', 'Computer Science'),
  (3, 'Diya Verma', 'diya.verma@college.edu', 'scrypt:32768:8:1$idcIy1SFE5ESIIu9$8e5477999fafa140df99c47b024c1222cc6790b55e8def298c5bb653cf1136aa98eb0e3ac9c99b9446e1c1e27e68ea3b56adb39889d3d2bbbf58ca2bab661e6c', 'student', 'EC2024014', 'Electronics & Comm');

INSERT IGNORE INTO events (id, title, description, category, event_date, venue, capacity, image_url, created_by) VALUES
  (1, 'AI & Cloud Symposium 2026', 'Explore generative AI, Kubernetes cloud architectures, and real-world engineering talks from alumni speakers.', 'Technology', DATE_ADD(NOW(), INTERVAL 5 DAY), 'Main Auditorium, Block A', 120, 'images/tech-symposium.svg', 1),
  (2, 'Campus HackFest 24H', '24-hour coding marathon where teams build and deploy full-stack solutions to campus sustainability challenges.', 'Hackathon', DATE_ADD(NOW(), INTERVAL 10 DAY), 'Innovation Center, 3rd Floor', 80, 'images/hackathon.svg', 1),
  (3, 'Aurora Cultural & Music Fest', 'An evening of live student bands, classical fusion dance, theatre performances, and campus art exhibitions.', 'Cultural', DATE_ADD(NOW(), INTERVAL 14 DAY), 'Open Air Amphitheatre', 250, 'images/cultural-fest.svg', 1),
  (4, 'Robotics & IoT Hands-on Expo', 'Build and test autonomous line-following bots and ESP32 IoT sensor nodes with guided faculty mentors.', 'Workshop', DATE_ADD(NOW(), INTERVAL 18 DAY), 'Mechatronics Lab, Block C', 60, 'images/robotics-expo.svg', 1),
  (5, 'Campus Placement & Career Summit', 'Resume clinics, mock technical interviews, and panel Q&A with hiring managers from top software firms.', 'Career', DATE_ADD(NOW(), INTERVAL 22 DAY), 'Seminar Hall 2, Placement Cell', 150, 'images/career-summit.svg', 1),
  (6, 'Inter-Department Annual Sports Meet', 'Track and field athletics, 3x3 basketball, table tennis, and relay championships across all departments.', 'Sports', DATE_ADD(NOW(), INTERVAL 26 DAY), 'University Sports Complex', 200, 'images/sports-meet.svg', 1);

INSERT IGNORE INTO registrations (student_id, event_id, responses_json) VALUES
  (2, 1, '[{"question": "Which symposium track interests you most?", "answer": "Cloud & Kubernetes"}, {"question": "Current experience level with Cloud / AI", "answer": "Intermediate"}, {"question": "Will you bring a laptop for the live demo?", "answer": "Yes"}]'),
  (2, 2, '[{"question": "Team Name (or enter ''Solo / Looking for Team'')", "answer": "CloudBuilders"}, {"question": "Your primary role in the hackathon", "answer": "Backend / DevOps"}, {"question": "Preferred tech stack / tools", "answer": "Python Flask, MySQL, Docker"}, {"question": "Meal & overnight accommodation preference", "answer": "Vegetarian (Overnight Stay)"}]'),
  (3, 1, '[{"question": "Which symposium track interests you most?", "answer": "Generative AI & LLMs"}, {"question": "Current experience level with Cloud / AI", "answer": "Beginner"}, {"question": "Will you bring a laptop for the live demo?", "answer": "Yes"}]'),
  (3, 4, '[{"question": "Prior Robotics / IoT experience", "answer": "Basic Arduino / ESP32"}, {"question": "Preferred hands-on workshop kit", "answer": "ESP32 IoT Sensor Node"}, {"question": "Will you bring your own laptop with IDE?", "answer": "Yes, bringing my laptop"}]');
