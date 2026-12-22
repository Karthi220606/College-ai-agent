
from langchain_core.tools import tool
from scraper import Scraper
from campus_navigation import CampusNavigation
import json
import os

import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CANTEEN_FILE = BASE_DIR / "canteen.json"

DATA_FILE = Path(__file__).parent / "college_info.txt"

class Functions:

    @tool
    def login(username: str, password: str) -> str:
        """Login the college website using username and password."""
        return "Successfully logged in"

    @tool
    def findclass(Date: str, class_: int) -> str:
        """Find which class is scheduled on a given date and hour."""
        return f"Data Structures on {Date}, during hour {class_}"
    
    @tool
    def findattendance(username:str,password:str, dob: str,year:int,semester:int)->str:
        """Login the college wensite using username,password,year and phase"""
        
        s=Scraper()
        if(semester %2==0):
               semester=2
        else:
             semester=1
        result=s.get_attendance(username,password,dob,year,semester)
        if result["success"]:
             return (
            f"Attendance is {result['attendance_percentage']}% "
            f"({result['working_hours']} working hours, {result['academic_year']})"
            )
        return "Could not fetch the attendance"
    
    @tool
    def assignment(assignment_no: int, subject: str, ques: str, last_date: str) -> str:
        """Store assignment details and prevent duplicates.

        Never generate or assume the assignment number.
        The teacher must explicitly provide all required fields.
        """

        if assignment_no is None or assignment_no <= 0:
            return "Please provide a valid assignment number."

        if not subject or not subject.strip():
            return "Please fill the subject field."

        if not ques or not ques.strip():
            return "Please fill the question field."

        if not last_date or not last_date.strip():
            return "Please fill the submission last date field."

        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "assignment.json"
        )

        if not os.path.exists(file_path):
            with open(file_path, "w", encoding="utf-8") as file:
                json.dump([], file, indent=4)

        with open(file_path, "r", encoding="utf-8") as file:
            assignments = json.load(file)

        # Check duplicate using subject, questions, and deadline
        for item in assignments:
            if (
                item["subject"].strip().casefold() == subject.strip().casefold()
                and item["ques"].strip().casefold() == ques.strip().casefold()
                and item["last_date"].strip() == last_date.strip()
            ):
                return "Duplicate assignment detected. This assignment is already saved."

        assignments.append({
            "assignment_no": assignment_no,
            "subject": subject.strip(),
            "ques": ques.strip(),
            "last_date": last_date.strip()
        })

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(assignments, file, indent=4)

        return f"Assignment saved successfully. File: {file_path}"


    @tool
    def navigation(start: str, destination: str) -> str:
        """Give college campus walking directions as numbered points."""

        campus = CampusNavigation()
        result = campus.navigate(start, destination)

        if not result["success"]:
            return result["message"]

        if not result["route"]:
            return result["message"]

        answer = [
            f"Route from {result['start']} to {result['destination']}:"
        ]

        for i, step in enumerate(result["route"][1:], start=1):
            answer.append(
                f"{i}. {step['instruction']}."
            )

        answer.append(
            f"\nYou have reached {result['destination']}."
        )
        answer.append(
            f"Total steps: {result['total_steps']}."
        )

        return "\n".join(answer)

    @tool
    def retrieve(assignment_no: int, subject: str) -> str:
        """Retrieve an existing assignment for a student using assignment number and subject."""

        file_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "assignment.json"
        )

        if not os.path.exists(file_path):
            return "No assignments found."

        with open(file_path, "r", encoding="utf-8") as file:
            assignments = json.load(file)

        for item in assignments:
            if (
                int(item.get("assignment_no", -1)) == assignment_no
                and item.get("subject", "").strip().casefold()
                == subject.strip().casefold()
            ):
                return (
                    f"Assignment No: {item['assignment_no']}\n"
                    f"Subject: {item['subject']}\n"
                    f"Questions: {item['ques']}\n"
                    f"Last Date: {item['last_date']}"
                )

        return "Assignment not found."

    @tool
    def price_list(canteen_name:str):
        """Using canteen name fetching the menu"""
        with open(CANTEEN_FILE, "r", encoding="utf-8") as file:
             data = json.load(file)

        for canteen in data["canteens"]:
            if canteen["name"].lower() == canteen_name.lower():
                menu = canteen["menu"]

                return "\n".join(
                    f"{item}: ₹{price}"
                    for item, price in menu.items()
                )

        return f"Canteen '{canteen_name}' not found."

    @tool
    def canteens_prices(canteen_name: str, food1: str) -> str:
        """Fetch the price of a food item from college canteens.
        Use 'all' as canteen_name to search every canteen.
        """

        with open(CANTEEN_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        results = []

        for canteen in data["canteens"]:
            if (
                canteen_name.lower() == "all"
                or canteen["name"].lower() == canteen_name.lower()
            ):
                for food, price in canteen["menu"].items():
                    if food1.lower().replace(" ", "_") == food.lower().replace(" ", "_"):
                        results.append(
                            f"{canteen['name']}: {food} - ₹{price}"
                        )

        if results:
            return "\n".join(results)

        return f"{food1} was not found in the requested canteen(s)."

    @tool
    def famous_food(food: str) -> str:
        """Find which college canteen is famous for a particular food."""

        with open(CANTEEN_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        for famous_items in data["famous"]:
            for food_name, canteen_name in famous_items.items():
                if food_name.lower().replace("_", " ") == food.lower().replace("_", " "):
                    if isinstance(canteen_name, list):
                        return (
                            f"{food} is famous at: "
                            + ", ".join(canteen_name)
                        )

                    return f"{food} is famous at: {canteen_name}"

        return f"No famous-food information found for {food}."


    @tool
    def search_college_data(question: str) -> str:
        """Retrieve college information from college_data.txt.
        Use this tool for questions about HiCET, departments,
        campus location, transportation, and college facilities.
        """
        if not DATA_FILE.exists():
            return "College data file was not found."

        content = DATA_FILE.read_text(encoding="utf-8")

        if not content.strip():
            return "College data file is empty."

        return content