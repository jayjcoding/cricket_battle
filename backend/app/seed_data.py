"""
Seed data for IPL cricket cards database.
150+ real IPL players with actual stats.
No Pakistani players. Rarity based on impact.
"""
from app.core.database import SessionLocal
from app.models.cricketer import Cricketer

# IPL Players Data: name, country, role, ipl_team, rarity, matches, runs, batting_avg, strike_rate, wickets, economy
CRICKETERS_DATA = [
    # LEGENDARY PLAYERS (15)
    {"name": "Virat Kohli", "country": "India", "role": "Batsman", "ipl_team": "RCB", "rarity": "legendary", "matches": 252, "runs": 8004, "batting_avg": 37.25, "strike_rate": 130.02, "wickets": 4, "economy": 8.83},
    {"name": "MS Dhoni", "country": "India", "role": "Wicketkeeper", "ipl_team": "CSK", "rarity": "legendary", "matches": 264, "runs": 5243, "batting_avg": 38.28, "strike_rate": 135.92, "wickets": 0, "economy": None},
    {"name": "Rohit Sharma", "country": "India", "role": "Batsman", "ipl_team": "MI", "rarity": "legendary", "matches": 257, "runs": 6628, "batting_avg": 29.42, "strike_rate": 130.05, "wickets": 15, "economy": 7.98},
    {"name": "AB de Villiers", "country": "South Africa", "role": "Batsman", "ipl_team": "RCB", "rarity": "legendary", "matches": 184, "runs": 5162, "batting_avg": 39.71, "strike_rate": 151.69, "wickets": 0, "economy": None},
    {"name": "Suresh Raina", "country": "India", "role": "Batsman", "ipl_team": "CSK", "rarity": "legendary", "matches": 205, "runs": 5528, "batting_avg": 32.52, "strike_rate": 136.76, "wickets": 25, "economy": 7.82},
    {"name": "Chris Gayle", "country": "West Indies", "role": "Batsman", "ipl_team": "RCB", "rarity": "legendary", "matches": 142, "runs": 4965, "batting_avg": 39.72, "strike_rate": 148.96, "wickets": 22, "economy": 8.46},
    {"name": "David Warner", "country": "Australia", "role": "Batsman", "ipl_team": "SRH", "rarity": "legendary", "matches": 184, "runs": 6565, "batting_avg": 41.60, "strike_rate": 139.97, "wickets": 0, "economy": None},
    {"name": "Lasith Malinga", "country": "Sri Lanka", "role": "Bowler", "ipl_team": "MI", "rarity": "legendary", "matches": 122, "runs": 234, "batting_avg": 8.36, "strike_rate": 115.84, "wickets": 170, "economy": 7.14},
    {"name": "Sunil Narine", "country": "West Indies", "role": "All-rounder", "ipl_team": "KKR", "rarity": "legendary", "matches": 177, "runs": 1438, "batting_avg": 17.77, "strike_rate": 168.51, "wickets": 178, "economy": 6.67},
    {"name": "Jasprit Bumrah", "country": "India", "role": "Bowler", "ipl_team": "MI", "rarity": "legendary", "matches": 133, "runs": 56, "batting_avg": 5.09, "strike_rate": 77.78, "wickets": 165, "economy": 7.39},
    {"name": "Rashid Khan", "country": "Afghanistan", "role": "Bowler", "ipl_team": "GT", "rarity": "legendary", "matches": 114, "runs": 353, "batting_avg": 14.70, "strike_rate": 141.08, "wickets": 130, "economy": 6.33},
    {"name": "Kieron Pollard", "country": "West Indies", "role": "All-rounder", "ipl_team": "MI", "rarity": "legendary", "matches": 189, "runs": 3412, "batting_avg": 28.67, "strike_rate": 147.32, "wickets": 69, "economy": 8.78},
    {"name": "Andre Russell", "country": "West Indies", "role": "All-rounder", "ipl_team": "KKR", "rarity": "legendary", "matches": 118, "runs": 2454, "batting_avg": 27.88, "strike_rate": 177.88, "wickets": 99, "economy": 9.15},
    {"name": "Hardik Pandya", "country": "India", "role": "All-rounder", "ipl_team": "MI", "rarity": "legendary", "matches": 139, "runs": 2525, "batting_avg": 28.26, "strike_rate": 147.10, "wickets": 62, "economy": 9.06},
    {"name": "Ravindra Jadeja", "country": "India", "role": "All-rounder", "ipl_team": "CSK", "rarity": "legendary", "matches": 226, "runs": 2692, "batting_avg": 26.65, "strike_rate": 127.61, "wickets": 152, "economy": 7.62},
    
    # RARE PLAYERS (45)
    {"name": "Shikhar Dhawan", "country": "India", "role": "Batsman", "ipl_team": "DC", "rarity": "rare", "matches": 222, "runs": 6769, "batting_avg": 34.53, "strike_rate": 126.64, "wickets": 0, "economy": None},
    {"name": "KL Rahul", "country": "India", "role": "Wicketkeeper", "ipl_team": "LSG", "rarity": "rare", "matches": 132, "runs": 4683, "batting_avg": 45.46, "strike_rate": 134.61, "wickets": 0, "economy": None},
    {"name": "Faf du Plessis", "country": "South Africa", "role": "Batsman", "ipl_team": "RCB", "rarity": "rare", "matches": 145, "runs": 4571, "batting_avg": 35.01, "strike_rate": 131.73, "wickets": 0, "economy": None},
    {"name": "Quinton de Kock", "country": "South Africa", "role": "Wicketkeeper", "ipl_team": "LSG", "rarity": "rare", "matches": 104, "runs": 2981, "batting_avg": 31.71, "strike_rate": 136.01, "wickets": 0, "economy": None},
    {"name": "Jos Buttler", "country": "England", "role": "Wicketkeeper", "ipl_team": "RR", "rarity": "rare", "matches": 107, "runs": 3478, "batting_avg": 38.22, "strike_rate": 150.23, "wickets": 0, "economy": None},
    {"name": "Rishabh Pant", "country": "India", "role": "Wicketkeeper", "ipl_team": "DC", "rarity": "rare", "matches": 111, "runs": 3284, "batting_avg": 35.05, "strike_rate": 148.41, "wickets": 0, "economy": None},
    {"name": "Shreyas Iyer", "country": "India", "role": "Batsman", "ipl_team": "KKR", "rarity": "rare", "matches": 115, "runs": 3127, "batting_avg": 31.90, "strike_rate": 124.47, "wickets": 0, "economy": None},
    {"name": "Sanju Samson", "country": "India", "role": "Wicketkeeper", "ipl_team": "RR", "rarity": "rare", "matches": 158, "runs": 4270, "batting_avg": 29.65, "strike_rate": 136.82, "wickets": 0, "economy": None},
    {"name": "Dinesh Karthik", "country": "India", "role": "Wicketkeeper", "ipl_team": "RCB", "rarity": "rare", "matches": 257, "runs": 4842, "batting_avg": 26.32, "strike_rate": 132.95, "wickets": 0, "economy": None},
    {"name": "Ruturaj Gaikwad", "country": "India", "role": "Batsman", "ipl_team": "CSK", "rarity": "rare", "matches": 62, "runs": 2302, "batting_avg": 40.38, "strike_rate": 136.29, "wickets": 0, "economy": None},
    {"name": "Shubman Gill", "country": "India", "role": "Batsman", "ipl_team": "GT", "rarity": "rare", "matches": 82, "runs": 2453, "batting_avg": 35.04, "strike_rate": 131.47, "wickets": 0, "economy": None},
    {"name": "Suryakumar Yadav", "country": "India", "role": "Batsman", "ipl_team": "MI", "rarity": "rare", "matches": 143, "runs": 3658, "batting_avg": 32.42, "strike_rate": 145.23, "wickets": 0, "economy": None},
    {"name": "Ishan Kishan", "country": "India", "role": "Wicketkeeper", "ipl_team": "MI", "rarity": "rare", "matches": 105, "runs": 2644, "batting_avg": 28.12, "strike_rate": 136.77, "wickets": 0, "economy": None},
    {"name": "Ravichandran Ashwin", "country": "India", "role": "Bowler", "ipl_team": "RR", "rarity": "rare", "matches": 193, "runs": 714, "batting_avg": 13.51, "strike_rate": 114.44, "wickets": 180, "economy": 6.79},
    {"name": "Yuzvendra Chahal", "country": "India", "role": "Bowler", "ipl_team": "RR", "rarity": "rare", "matches": 145, "runs": 73, "batting_avg": 5.62, "strike_rate": 73.74, "wickets": 187, "economy": 7.67},
    {"name": "Bhuvneshwar Kumar", "country": "India", "role": "Bowler", "ipl_team": "SRH", "rarity": "rare", "matches": 176, "runs": 334, "batting_avg": 9.27, "strike_rate": 97.95, "wickets": 181, "economy": 7.31},
    {"name": "Mohammed Shami", "country": "India", "role": "Bowler", "ipl_team": "GT", "rarity": "rare", "matches": 110, "runs": 113, "batting_avg": 6.28, "strike_rate": 84.96, "wickets": 130, "economy": 8.26},
    {"name": "Trent Boult", "country": "New Zealand", "role": "Bowler", "ipl_team": "RR", "rarity": "rare", "matches": 78, "runs": 35, "batting_avg": 3.50, "strike_rate": 60.34, "wickets": 89, "economy": 8.12},
    {"name": "Kagiso Rabada", "country": "South Africa", "role": "Bowler", "ipl_team": "PBKS", "rarity": "rare", "matches": 63, "runs": 97, "batting_avg": 8.81, "strike_rate": 118.29, "wickets": 86, "economy": 8.24},
    {"name": "Mitchell Starc", "country": "Australia", "role": "Bowler", "ipl_team": "KKR", "rarity": "rare", "matches": 28, "runs": 46, "batting_avg": 9.20, "strike_rate": 102.22, "wickets": 51, "economy": 7.61},
    {"name": "Pat Cummins", "country": "Australia", "role": "Bowler", "ipl_team": "SRH", "rarity": "rare", "matches": 50, "runs": 445, "batting_avg": 20.23, "strike_rate": 158.36, "wickets": 52, "economy": 8.79},
    {"name": "Dwayne Bravo", "country": "West Indies", "role": "All-rounder", "ipl_team": "CSK", "rarity": "rare", "matches": 161, "runs": 1560, "batting_avg": 22.93, "strike_rate": 131.42, "wickets": 183, "economy": 8.38},
    {"name": "Shane Watson", "country": "Australia", "role": "All-rounder", "ipl_team": "CSK", "rarity": "rare", "matches": 145, "runs": 3874, "batting_avg": 31.41, "strike_rate": 137.91, "wickets": 92, "economy": 8.41},
    {"name": "Glenn Maxwell", "country": "Australia", "role": "All-rounder", "ipl_team": "RCB", "rarity": "rare", "matches": 122, "runs": 2477, "batting_avg": 24.03, "strike_rate": 154.85, "wickets": 30, "economy": 8.32},
    {"name": "Marcus Stoinis", "country": "Australia", "role": "All-rounder", "ipl_team": "LSG", "rarity": "rare", "matches": 79, "runs": 1395, "batting_avg": 26.32, "strike_rate": 136.26, "wickets": 34, "economy": 9.35},
    {"name": "Sam Curran", "country": "England", "role": "All-rounder", "ipl_team": "PBKS", "rarity": "rare", "matches": 55, "runs": 509, "batting_avg": 21.21, "strike_rate": 139.29, "wickets": 49, "economy": 8.79},
    {"name": "Moeen Ali", "country": "England", "role": "All-rounder", "ipl_team": "CSK", "rarity": "rare", "matches": 67, "runs": 879, "batting_avg": 21.95, "strike_rate": 136.18, "wickets": 36, "economy": 7.32},
    {"name": "Ben Stokes", "country": "England", "role": "All-rounder", "ipl_team": "CSK", "rarity": "rare", "matches": 59, "runs": 920, "batting_avg": 25.55, "strike_rate": 128.31, "wickets": 28, "economy": 8.56},
    {"name": "Axar Patel", "country": "India", "role": "All-rounder", "ipl_team": "DC", "rarity": "rare", "matches": 134, "runs": 1177, "batting_avg": 22.17, "strike_rate": 139.12, "wickets": 106, "economy": 7.41},
    {"name": "Washington Sundar", "country": "India", "role": "All-rounder", "ipl_team": "SRH", "rarity": "rare", "matches": 62, "runs": 407, "batting_avg": 18.50, "strike_rate": 120.77, "wickets": 47, "economy": 6.93},
    {"name": "Deepak Chahar", "country": "India", "role": "Bowler", "ipl_team": "CSK", "rarity": "rare", "matches": 92, "runs": 196, "batting_avg": 11.53, "strike_rate": 107.69, "wickets": 86, "economy": 7.80},
    {"name": "Shardul Thakur", "country": "India", "role": "Bowler", "ipl_team": "CSK", "rarity": "rare", "matches": 89, "runs": 267, "batting_avg": 11.61, "strike_rate": 134.85, "wickets": 86, "economy": 8.88},
    {"name": "Arshdeep Singh", "country": "India", "role": "Bowler", "ipl_team": "PBKS", "rarity": "rare", "matches": 65, "runs": 18, "batting_avg": 2.57, "strike_rate": 60.00, "wickets": 76, "economy": 8.67},
    {"name": "Kuldeep Yadav", "country": "India", "role": "Bowler", "ipl_team": "DC", "rarity": "rare", "matches": 79, "runs": 68, "batting_avg": 5.67, "strike_rate": 74.73, "wickets": 72, "economy": 8.22},
    {"name": "Krunal Pandya", "country": "India", "role": "All-rounder", "ipl_team": "LSG", "rarity": "rare", "matches": 114, "runs": 1326, "batting_avg": 24.11, "strike_rate": 126.72, "wickets": 71, "economy": 7.44},
    {"name": "Rahul Tripathi", "country": "India", "role": "Batsman", "ipl_team": "SRH", "rarity": "rare", "matches": 93, "runs": 2265, "batting_avg": 27.62, "strike_rate": 139.95, "wickets": 0, "economy": None},
    {"name": "Devdutt Padikkal", "country": "India", "role": "Batsman", "ipl_team": "RR", "rarity": "rare", "matches": 62, "runs": 1679, "batting_avg": 29.98, "strike_rate": 127.35, "wickets": 0, "economy": None},
    {"name": "Prithvi Shaw", "country": "India", "role": "Batsman", "ipl_team": "DC", "rarity": "rare", "matches": 63, "runs": 1588, "batting_avg": 25.61, "strike_rate": 147.04, "wickets": 0, "economy": None},
    {"name": "Ambati Rayudu", "country": "India", "role": "Batsman", "ipl_team": "CSK", "rarity": "rare", "matches": 188, "runs": 4329, "batting_avg": 28.86, "strike_rate": 127.56, "wickets": 0, "economy": None},
    {"name": "Robin Uthappa", "country": "India", "role": "Batsman", "ipl_team": "KKR", "rarity": "rare", "matches": 205, "runs": 4952, "batting_avg": 27.67, "strike_rate": 130.35, "wickets": 5, "economy": 12.18},
    {"name": "Mayank Agarwal", "country": "India", "role": "Batsman", "ipl_team": "PBKS", "rarity": "rare", "matches": 117, "runs": 2954, "batting_avg": 26.85, "strike_rate": 135.74, "wickets": 0, "economy": None},
    {"name": "Wriddhiman Saha", "country": "India", "role": "Wicketkeeper", "ipl_team": "GT", "rarity": "rare", "matches": 158, "runs": 2922, "batting_avg": 25.84, "strike_rate": 128.63, "wickets": 0, "economy": None},
    {"name": "Nicholas Pooran", "country": "West Indies", "role": "Wicketkeeper", "ipl_team": "LSG", "rarity": "rare", "matches": 66, "runs": 1243, "batting_avg": 23.45, "strike_rate": 149.34, "wickets": 0, "economy": None},
    {"name": "Heinrich Klaasen", "country": "South Africa", "role": "Wicketkeeper", "ipl_team": "SRH", "rarity": "rare", "matches": 26, "runs": 776, "batting_avg": 38.80, "strike_rate": 171.04, "wickets": 0, "economy": None},
    {"name": "David Miller", "country": "South Africa", "role": "Batsman", "ipl_team": "GT", "rarity": "rare", "matches": 127, "runs": 2587, "batting_avg": 31.93, "strike_rate": 138.49, "wickets": 0, "economy": None},
    
    # COMMON PLAYERS (90+)
    {"name": "Manish Pandey", "country": "India", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 172, "runs": 3942, "batting_avg": 29.64, "strike_rate": 121.42, "wickets": 0, "economy": None},
    {"name": "Ajinkya Rahane", "country": "India", "role": "Batsman", "ipl_team": "CSK", "rarity": "common", "matches": 179, "runs": 4074, "batting_avg": 28.64, "strike_rate": 120.12, "wickets": 0, "economy": None},
    {"name": "Gautam Gambhir", "country": "India", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 154, "runs": 4217, "batting_avg": 31.23, "strike_rate": 123.89, "wickets": 0, "economy": None},
    {"name": "Virender Sehwag", "country": "India", "role": "Batsman", "ipl_team": "DD", "rarity": "common", "matches": 104, "runs": 2728, "batting_avg": 27.56, "strike_rate": 155.44, "wickets": 6, "economy": 8.42},
    {"name": "Yuvraj Singh", "country": "India", "role": "All-rounder", "ipl_team": "PBKS", "rarity": "common", "matches": 132, "runs": 2754, "batting_avg": 24.14, "strike_rate": 129.71, "wickets": 27, "economy": 8.04},
    {"name": "Jacques Kallis", "country": "South Africa", "role": "All-rounder", "ipl_team": "KKR", "rarity": "common", "matches": 98, "runs": 2427, "batting_avg": 31.91, "strike_rate": 106.46, "wickets": 33, "economy": 7.38},
    {"name": "Harbhajan Singh", "country": "India", "role": "Bowler", "ipl_team": "MI", "rarity": "common", "matches": 163, "runs": 829, "batting_avg": 13.60, "strike_rate": 113.90, "wickets": 150, "economy": 7.05},
    {"name": "Amit Mishra", "country": "India", "role": "Bowler", "ipl_team": "DC", "rarity": "common", "matches": 154, "runs": 313, "batting_avg": 8.71, "strike_rate": 98.74, "wickets": 166, "economy": 7.35},
    {"name": "Piyush Chawla", "country": "India", "role": "Bowler", "ipl_team": "KKR", "rarity": "common", "matches": 165, "runs": 476, "batting_avg": 12.52, "strike_rate": 107.68, "wickets": 157, "economy": 7.88},
    {"name": "Umesh Yadav", "country": "India", "role": "Bowler", "ipl_team": "KKR", "rarity": "common", "matches": 139, "runs": 157, "batting_avg": 5.23, "strike_rate": 88.70, "wickets": 136, "economy": 8.63},
    {"name": "Varun Chakravarthy", "country": "India", "role": "Bowler", "ipl_team": "KKR", "rarity": "common", "matches": 51, "runs": 24, "batting_avg": 6.00, "strike_rate": 82.76, "wickets": 59, "economy": 7.01},
    {"name": "Harshal Patel", "country": "India", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 104, "runs": 329, "batting_avg": 12.19, "strike_rate": 127.52, "wickets": 128, "economy": 8.60},
    {"name": "Mohammed Siraj", "country": "India", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 80, "runs": 35, "batting_avg": 4.38, "strike_rate": 70.00, "wickets": 77, "economy": 9.02},
    {"name": "Sandeep Sharma", "country": "India", "role": "Bowler", "ipl_team": "SRH", "rarity": "common", "matches": 104, "runs": 41, "batting_avg": 2.73, "strike_rate": 56.16, "wickets": 110, "economy": 7.73},
    {"name": "Siddharth Kaul", "country": "India", "role": "Bowler", "ipl_team": "SRH", "rarity": "common", "matches": 62, "runs": 33, "batting_avg": 3.67, "strike_rate": 71.74, "wickets": 57, "economy": 8.54},
    {"name": "T Natarajan", "country": "India", "role": "Bowler", "ipl_team": "SRH", "rarity": "common", "matches": 50, "runs": 18, "batting_avg": 2.57, "strike_rate": 58.06, "wickets": 60, "economy": 8.22},
    {"name": "Avesh Khan", "country": "India", "role": "Bowler", "ipl_team": "LSG", "rarity": "common", "matches": 58, "runs": 27, "batting_avg": 4.50, "strike_rate": 72.97, "wickets": 70, "economy": 8.78},
    {"name": "Tushar Deshpande", "country": "India", "role": "Bowler", "ipl_team": "CSK", "rarity": "common", "matches": 40, "runs": 12, "batting_avg": 3.00, "strike_rate": 63.16, "wickets": 47, "economy": 9.32},
    {"name": "Mohit Sharma", "country": "India", "role": "Bowler", "ipl_team": "GT", "rarity": "common", "matches": 104, "runs": 71, "batting_avg": 5.07, "strike_rate": 79.78, "wickets": 95, "economy": 8.14},
    {"name": "Jaydev Unadkat", "country": "India", "role": "Bowler", "ipl_team": "RR", "rarity": "common", "matches": 98, "runs": 124, "batting_avg": 10.33, "strike_rate": 100.81, "wickets": 92, "economy": 8.59},
    {"name": "Mukesh Choudhary", "country": "India", "role": "Bowler", "ipl_team": "CSK", "rarity": "common", "matches": 18, "runs": 8, "batting_avg": 4.00, "strike_rate": 53.33, "wickets": 19, "economy": 9.22},
    {"name": "Anrich Nortje", "country": "South Africa", "role": "Bowler", "ipl_team": "DC", "rarity": "common", "matches": 36, "runs": 26, "batting_avg": 5.20, "strike_rate": 81.25, "wickets": 48, "economy": 7.92},
    {"name": "Lockie Ferguson", "country": "New Zealand", "role": "Bowler", "ipl_team": "GT", "rarity": "common", "matches": 31, "runs": 15, "batting_avg": 5.00, "strike_rate": 65.22, "wickets": 35, "economy": 8.55},
    {"name": "Adam Zampa", "country": "Australia", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 13, "runs": 12, "batting_avg": 6.00, "strike_rate": 70.59, "wickets": 13, "economy": 8.00},
    {"name": "Imran Tahir", "country": "South Africa", "role": "Bowler", "ipl_team": "CSK", "rarity": "common", "matches": 68, "runs": 26, "batting_avg": 4.33, "strike_rate": 76.47, "wickets": 82, "economy": 7.22},
    {"name": "Alzarri Joseph", "country": "West Indies", "role": "Bowler", "ipl_team": "GT", "rarity": "common", "matches": 32, "runs": 43, "batting_avg": 7.17, "strike_rate": 95.56, "wickets": 46, "economy": 8.56},
    {"name": "Jason Holder", "country": "West Indies", "role": "All-rounder", "ipl_team": "RR", "rarity": "common", "matches": 38, "runs": 241, "batting_avg": 15.06, "strike_rate": 122.34, "wickets": 37, "economy": 8.98},
    {"name": "Chris Morris", "country": "South Africa", "role": "All-rounder", "ipl_team": "RR", "rarity": "common", "matches": 80, "runs": 574, "batting_avg": 23.92, "strike_rate": 157.69, "wickets": 80, "economy": 7.84},
    {"name": "Mitchell Marsh", "country": "Australia", "role": "All-rounder", "ipl_team": "DC", "rarity": "common", "matches": 37, "runs": 616, "batting_avg": 25.67, "strike_rate": 134.21, "wickets": 13, "economy": 8.91},
    {"name": "Liam Livingstone", "country": "England", "role": "All-rounder", "ipl_team": "PBKS", "rarity": "common", "matches": 28, "runs": 593, "batting_avg": 26.95, "strike_rate": 165.27, "wickets": 11, "economy": 9.12},
    {"name": "Phil Salt", "country": "England", "role": "Wicketkeeper", "ipl_team": "DC", "rarity": "common", "matches": 14, "runs": 435, "batting_avg": 31.07, "strike_rate": 166.03, "wickets": 0, "economy": None},
    {"name": "Tristan Stubbs", "country": "South Africa", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 16, "runs": 358, "batting_avg": 35.80, "strike_rate": 174.63, "wickets": 0, "economy": None},
    {"name": "Travis Head", "country": "Australia", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 17, "runs": 567, "batting_avg": 40.50, "strike_rate": 191.55, "wickets": 0, "economy": None},
    {"name": "Rachin Ravindra", "country": "New Zealand", "role": "All-rounder", "ipl_team": "CSK", "rarity": "common", "matches": 14, "runs": 222, "batting_avg": 18.50, "strike_rate": 141.40, "wickets": 0, "economy": None},
    {"name": "Jake Fraser-McGurk", "country": "Australia", "role": "Batsman", "ipl_team": "DC", "rarity": "common", "matches": 9, "runs": 330, "batting_avg": 41.25, "strike_rate": 234.04, "wickets": 0, "economy": None},
    {"name": "Yashasvi Jaiswal", "country": "India", "role": "Batsman", "ipl_team": "RR", "rarity": "common", "matches": 39, "runs": 1168, "batting_avg": 32.44, "strike_rate": 163.22, "wickets": 0, "economy": None},
    {"name": "Abhishek Sharma", "country": "India", "role": "All-rounder", "ipl_team": "SRH", "rarity": "common", "matches": 44, "runs": 1025, "batting_avg": 27.70, "strike_rate": 167.10, "wickets": 8, "economy": 9.45},
    {"name": "Nitish Rana", "country": "India", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 103, "runs": 2404, "batting_avg": 25.31, "strike_rate": 135.21, "wickets": 15, "economy": 8.21},
    {"name": "Venkatesh Iyer", "country": "India", "role": "All-rounder", "ipl_team": "KKR", "rarity": "common", "matches": 40, "runs": 901, "batting_avg": 27.30, "strike_rate": 130.53, "wickets": 8, "economy": 9.33},
    {"name": "Rinku Singh", "country": "India", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 42, "runs": 883, "batting_avg": 35.32, "strike_rate": 149.41, "wickets": 0, "economy": None},
    {"name": "Tilak Varma", "country": "India", "role": "Batsman", "ipl_team": "MI", "rarity": "common", "matches": 36, "runs": 906, "batting_avg": 30.20, "strike_rate": 139.38, "wickets": 0, "economy": None},
    {"name": "Dhruv Jurel", "country": "India", "role": "Wicketkeeper", "ipl_team": "RR", "rarity": "common", "matches": 14, "runs": 190, "batting_avg": 21.11, "strike_rate": 140.74, "wickets": 0, "economy": None},
    {"name": "Riyan Parag", "country": "India", "role": "All-rounder", "ipl_team": "RR", "rarity": "common", "matches": 68, "runs": 1135, "batting_avg": 24.13, "strike_rate": 139.95, "wickets": 6, "economy": 9.67},
    {"name": "Anuj Rawat", "country": "India", "role": "Wicketkeeper", "ipl_team": "RCB", "rarity": "common", "matches": 24, "runs": 374, "batting_avg": 18.70, "strike_rate": 123.84, "wickets": 0, "economy": None},
    {"name": "Rajat Patidar", "country": "India", "role": "Batsman", "ipl_team": "RCB", "rarity": "common", "matches": 26, "runs": 649, "batting_avg": 32.45, "strike_rate": 156.64, "wickets": 0, "economy": None},
    {"name": "Ayush Badoni", "country": "India", "role": "Batsman", "ipl_team": "LSG", "rarity": "common", "matches": 36, "runs": 674, "batting_avg": 26.96, "strike_rate": 140.42, "wickets": 0, "economy": None},
    {"name": "Tim David", "country": "Singapore", "role": "Batsman", "ipl_team": "MI", "rarity": "common", "matches": 29, "runs": 431, "batting_avg": 28.73, "strike_rate": 172.40, "wickets": 0, "economy": None},
    {"name": "Cameron Green", "country": "Australia", "role": "All-rounder", "ipl_team": "MI", "rarity": "common", "matches": 14, "runs": 452, "batting_avg": 37.67, "strike_rate": 180.08, "wickets": 10, "economy": 9.75},
    {"name": "Gerald Coetzee", "country": "South Africa", "role": "Bowler", "ipl_team": "MI", "rarity": "common", "matches": 11, "runs": 28, "batting_avg": 7.00, "strike_rate": 93.33, "wickets": 14, "economy": 10.62},
    {"name": "Spencer Johnson", "country": "Australia", "role": "Bowler", "ipl_team": "GT", "rarity": "common", "matches": 9, "runs": 4, "batting_avg": 2.00, "strike_rate": 44.44, "wickets": 14, "economy": 9.30},
    {"name": "Shivam Dube", "country": "India", "role": "All-rounder", "ipl_team": "CSK", "rarity": "common", "matches": 70, "runs": 1308, "batting_avg": 26.16, "strike_rate": 146.48, "wickets": 18, "economy": 9.51},
    {"name": "Rahul Tewatia", "country": "India", "role": "All-rounder", "ipl_team": "GT", "rarity": "common", "matches": 89, "runs": 1204, "batting_avg": 23.61, "strike_rate": 138.39, "wickets": 28, "economy": 8.44},
    {"name": "Vijay Shankar", "country": "India", "role": "All-rounder", "ipl_team": "GT", "rarity": "common", "matches": 73, "runs": 920, "batting_avg": 22.44, "strike_rate": 120.58, "wickets": 17, "economy": 8.79},
    {"name": "Shahrukh Khan", "country": "India", "role": "Batsman", "ipl_team": "PBKS", "rarity": "common", "matches": 35, "runs": 470, "batting_avg": 22.38, "strike_rate": 145.51, "wickets": 0, "economy": None},
    {"name": "Jonny Bairstow", "country": "England", "role": "Wicketkeeper", "ipl_team": "PBKS", "rarity": "common", "matches": 44, "runs": 1038, "batting_avg": 27.31, "strike_rate": 142.38, "wickets": 0, "economy": None},
    {"name": "Shimron Hetmyer", "country": "West Indies", "role": "Batsman", "ipl_team": "RR", "rarity": "common", "matches": 57, "runs": 991, "batting_avg": 30.97, "strike_rate": 159.71, "wickets": 0, "economy": None},
    {"name": "Aiden Markram", "country": "South Africa", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 38, "runs": 775, "batting_avg": 23.48, "strike_rate": 128.53, "wickets": 4, "economy": 6.58},
    {"name": "Marco Jansen", "country": "South Africa", "role": "All-rounder", "ipl_team": "SRH", "rarity": "common", "matches": 19, "runs": 135, "batting_avg": 13.50, "strike_rate": 145.16, "wickets": 20, "economy": 9.12},
    {"name": "Romario Shepherd", "country": "West Indies", "role": "All-rounder", "ipl_team": "GT", "rarity": "common", "matches": 16, "runs": 111, "batting_avg": 12.33, "strike_rate": 147.33, "wickets": 14, "economy": 9.78},
    {"name": "Kumar Sangakkara", "country": "Sri Lanka", "role": "Wicketkeeper", "ipl_team": "SRH", "rarity": "common", "matches": 71, "runs": 1576, "batting_avg": 25.83, "strike_rate": 111.70, "wickets": 0, "economy": None},
    {"name": "Mahela Jayawardene", "country": "Sri Lanka", "role": "Batsman", "ipl_team": "PBKS", "rarity": "common", "matches": 80, "runs": 1493, "batting_avg": 22.62, "strike_rate": 118.25, "wickets": 0, "economy": None},
    {"name": "Brendon McCullum", "country": "New Zealand", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 109, "runs": 2880, "batting_avg": 27.69, "strike_rate": 131.63, "wickets": 0, "economy": None},
    {"name": "Kane Williamson", "country": "New Zealand", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 80, "runs": 2101, "batting_avg": 36.85, "strike_rate": 125.67, "wickets": 0, "economy": None},
    {"name": "Ross Taylor", "country": "New Zealand", "role": "Batsman", "ipl_team": "RR", "rarity": "common", "matches": 45, "runs": 753, "batting_avg": 21.51, "strike_rate": 114.18, "wickets": 0, "economy": None},
    {"name": "Devon Conway", "country": "New Zealand", "role": "Batsman", "ipl_team": "CSK", "rarity": "common", "matches": 24, "runs": 672, "batting_avg": 33.60, "strike_rate": 133.60, "wickets": 0, "economy": None},
    {"name": "Daryl Mitchell", "country": "New Zealand", "role": "All-rounder", "ipl_team": "RCB", "rarity": "common", "matches": 3, "runs": 64, "batting_avg": 21.33, "strike_rate": 141.76, "wickets": 0, "economy": None},
    {"name": "JP Duminy", "country": "South Africa", "role": "All-rounder", "ipl_team": "DC", "rarity": "common", "matches": 91, "runs": 1539, "batting_avg": 26.10, "strike_rate": 126.98, "wickets": 14, "economy": 7.67},
    {"name": "Hashim Amla", "country": "South Africa", "role": "Batsman", "ipl_team": "PBKS", "rarity": "common", "matches": 46, "runs": 1075, "batting_avg": 27.56, "strike_rate": 110.26, "wickets": 0, "economy": None},
    {"name": "Shaun Marsh", "country": "Australia", "role": "Batsman", "ipl_team": "PBKS", "rarity": "common", "matches": 71, "runs": 2079, "batting_avg": 32.98, "strike_rate": 133.44, "wickets": 0, "economy": None},
    {"name": "Aaron Finch", "country": "Australia", "role": "Batsman", "ipl_team": "RCB", "rarity": "common", "matches": 92, "runs": 2005, "batting_avg": 24.45, "strike_rate": 127.38, "wickets": 0, "economy": None},
    {"name": "Matt Short", "country": "Australia", "role": "All-rounder", "ipl_team": "RR", "rarity": "common", "matches": 4, "runs": 96, "batting_avg": 24.00, "strike_rate": 164.36, "wickets": 0, "economy": None},
    {"name": "Matthew Wade", "country": "Australia", "role": "Wicketkeeper", "ipl_team": "GT", "rarity": "common", "matches": 19, "runs": 346, "batting_avg": 21.63, "strike_rate": 143.56, "wickets": 0, "economy": None},
    {"name": "Josh Hazlewood", "country": "Australia", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 33, "runs": 7, "batting_avg": 1.75, "strike_rate": 43.75, "wickets": 39, "economy": 8.22},
    {"name": "Nathan Coulter-Nile", "country": "Australia", "role": "Bowler", "ipl_team": "MI", "rarity": "common", "matches": 51, "runs": 183, "batting_avg": 15.25, "strike_rate": 148.78, "wickets": 40, "economy": 8.26},
    {"name": "James Faulkner", "country": "Australia", "role": "All-rounder", "ipl_team": "RR", "rarity": "common", "matches": 42, "runs": 336, "batting_avg": 18.67, "strike_rate": 129.85, "wickets": 34, "economy": 8.18},
    {"name": "Chris Lynn", "country": "Australia", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 65, "runs": 1329, "batting_avg": 23.32, "strike_rate": 140.28, "wickets": 0, "economy": None},
    {"name": "Eoin Morgan", "country": "England", "role": "Batsman", "ipl_team": "KKR", "rarity": "common", "matches": 99, "runs": 1505, "batting_avg": 21.50, "strike_rate": 126.37, "wickets": 0, "economy": None},
    {"name": "Jason Roy", "country": "England", "role": "Batsman", "ipl_team": "SRH", "rarity": "common", "matches": 23, "runs": 416, "batting_avg": 22.00, "strike_rate": 138.82, "wickets": 0, "economy": None},
    {"name": "Will Jacks", "country": "England", "role": "All-rounder", "ipl_team": "RCB", "rarity": "common", "matches": 14, "runs": 260, "batting_avg": 21.67, "strike_rate": 175.68, "wickets": 5, "economy": 7.62},
    {"name": "Harry Brook", "country": "England", "role": "Batsman", "ipl_team": "DC", "rarity": "common", "matches": 11, "runs": 190, "batting_avg": 27.14, "strike_rate": 147.29, "wickets": 0, "economy": None},
    {"name": "Adil Rashid", "country": "England", "role": "Bowler", "ipl_team": "SRH", "rarity": "common", "matches": 11, "runs": 2, "batting_avg": 2.00, "strike_rate": 50.00, "wickets": 10, "economy": 6.67},
    {"name": "Mark Wood", "country": "England", "role": "Bowler", "ipl_team": "LSG", "rarity": "common", "matches": 12, "runs": 8, "batting_avg": 2.67, "strike_rate": 72.73, "wickets": 16, "economy": 9.03},
    {"name": "Reece Topley", "country": "England", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 6, "runs": 6, "batting_avg": 3.00, "strike_rate": 60.00, "wickets": 8, "economy": 9.54},
    {"name": "Jofra Archer", "country": "England", "role": "Bowler", "ipl_team": "RCB", "rarity": "common", "matches": 35, "runs": 113, "batting_avg": 12.56, "strike_rate": 148.68, "wickets": 46, "economy": 7.13},
    {"name": "David Willey", "country": "England", "role": "All-rounder", "ipl_team": "CSK", "rarity": "common", "matches": 17, "runs": 135, "batting_avg": 15.00, "strike_rate": 108.00, "wickets": 11, "economy": 8.51},
    {"name": "Chris Woakes", "country": "England", "role": "All-rounder", "ipl_team": "RCB", "rarity": "common", "matches": 26, "runs": 168, "batting_avg": 16.80, "strike_rate": 105.00, "wickets": 26, "economy": 8.04},
    {"name": "Mitchell Santner", "country": "New Zealand", "role": "All-rounder", "ipl_team": "CSK", "rarity": "common", "matches": 39, "runs": 166, "batting_avg": 13.83, "strike_rate": 115.28, "wickets": 28, "economy": 7.18},
    {"name": "Tim Southee", "country": "New Zealand", "role": "Bowler", "ipl_team": "KKR", "rarity": "common", "matches": 45, "runs": 62, "batting_avg": 5.64, "strike_rate": 98.41, "wickets": 43, "economy": 8.68},
    {"name": "Adam Milne", "country": "New Zealand", "role": "Bowler", "ipl_team": "MI", "rarity": "common", "matches": 11, "runs": 3, "batting_avg": 1.50, "strike_rate": 37.50, "wickets": 8, "economy": 8.39},
    {"name": "Mustafizur Rahman", "country": "Bangladesh", "role": "Bowler", "ipl_team": "DC", "rarity": "common", "matches": 44, "runs": 17, "batting_avg": 5.67, "strike_rate": 68.00, "wickets": 54, "economy": 7.49},
    {"name": "Noor Ahmad", "country": "Afghanistan", "role": "Bowler", "ipl_team": "GT", "rarity": "common", "matches": 14, "runs": 5, "batting_avg": 2.50, "strike_rate": 62.50, "wickets": 16, "economy": 8.51},
]


def seed_database():
    """Seed the database with IPL cricketer data if empty."""
    db = SessionLocal()
    try:
        # Check if data already exists
        existing_count = db.query(Cricketer).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} cricketers. Skipping seed.")
            return
        
        # Add all cricketers
        for cricketer_data in CRICKETERS_DATA:
            cricketer = Cricketer(**cricketer_data)
            db.add(cricketer)
        
        db.commit()
        print(f"✅ Seeded {len(CRICKETERS_DATA)} IPL cricketers to database!")
        print(f"   - Legendary: {sum(1 for c in CRICKETERS_DATA if c['rarity'] == 'legendary')}")
        print(f"   - Rare: {sum(1 for c in CRICKETERS_DATA if c['rarity'] == 'rare')}")
        print(f"   - Common: {sum(1 for c in CRICKETERS_DATA if c['rarity'] == 'common')}")
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()
