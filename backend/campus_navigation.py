
from collections import deque


class CampusNavigation:

    def __init__(self):
        self.locations = [
            "Main Entrance",
            "Main Block",
            "Main Block Entry",
            "CSE Classroom - Main Block",
            "AI ML Classroom - Main Block",
            "IT Classroom - Main Block",
            "ECE Classroom - Main Block",
            "EEE Classroom - Main Block",
            "E&I Classroom - Main Block",
            "Nithya Xerox",
            "Shoba Canteen",
            "Badminton Court",
            "Sitting Area",
            "Buddha Statue",
            "Thiruvalluvar Statue",
            "Parking",
            "Staff Junction",
            "Central Junction",
            "CSE Lab Block",
            "CSE Lab - First Floor",
            "Mech and Civil Classroom - Second Floor",
            "Ganga Hall",
            "Abdul Kalam Auditorium",
            "Mens Toilet",
            "Ground",
            "Ground West Junction",
            "Ground East Junction",
            "Foodie Canteen",
            "No. 4 Canteen",
            "M.D.S Canteen",
            "Swathi Xerox",
            "First Year Block",
            "Kurunji Hall",
            "Kurunji Mullai Malls",
            "Grill Chicken Canteen",
            "Second Third Fourth Year Hostel",
            "First Year Hostel",
            "Girls Hostel",
            "Aramudhu Canteen",
            "Polytechnic College",
            "Exit 2",
            "South Junction",
            "Exit 1"
        ]

        self.graph = {}
        self.create_graph()

    def connect(
        self,
        source,
        destination,
        forward_instruction,
        backward_instruction
    ):
        if source not in self.graph:
            self.graph[source] = []

        if destination not in self.graph:
            self.graph[destination] = []

        self.graph[source].append({
            "destination": destination,
            "instruction": forward_instruction
        })

        self.graph[destination].append({
            "destination": source,
            "instruction": backward_instruction
        })

    def create_graph(self):

        connections = [

            # Main entrance and Main Block
            (
                "Main Entrance", "Main Block",
                "Walk from Main Entrance to Main Block",
                "Exit Main Block and reach Main Entrance"
            ),

            (
                "Main Block", "Main Block Entry",
                "Enter Main Block",
                "Exit Main Block and reach Main Entrance"
            ),

            # Departments inside Main Block
            (
                "Main Block", "CSE Classroom - Main Block",
                "Reach the CSE classroom inside Main Block",
                "Exit the CSE classroom and reach Main Block"
            ),

            (
                "Main Block", "AI ML Classroom - Main Block",
                "Reach the AI and ML classroom inside Main Block",
                "Exit the AI and ML classroom and reach Main Block"
            ),

            (
                "Main Block", "IT Classroom - Main Block",
                "Reach the IT classroom inside Main Block",
                "Exit the IT classroom and reach Main Block"
            ),

            (
                "Main Block", "ECE Classroom - Main Block",
                "Reach the ECE classroom inside Main Block",
                "Exit the ECE classroom and reach Main Block"
            ),

            (
                "Main Block", "EEE Classroom - Main Block",
                "Reach the EEE classroom inside Main Block",
                "Exit the EEE classroom and reach Main Block"
            ),

            (
                "Main Block", "E&I Classroom - Main Block",
                "Reach the E&I classroom inside Main Block",
                "Exit the E&I classroom and reach Main Block"
            ),

            # Main Block surroundings
            (
                "Main Block Entry", "Nithya Xerox",
                "Walk towards Nithya Xerox",
                "Walk back to Main Block Entry"
            ),

            (
                "Nithya Xerox", "Shoba Canteen",
                "Walk towards Shoba Canteen",
                "Walk back towards Nithya Xerox"
            ),

            (
                "Shoba Canteen", "Badminton Court",
                "Walk towards Badminton Court",
                "Walk back towards Shoba Canteen"
            ),

            (
                "Badminton Court", "Sitting Area",
                "Walk towards Sitting Area",
                "Walk back towards Badminton Court"
            ),

            (
                "Sitting Area", "Buddha Statue",
                "Walk towards Buddha Statue",
                "Walk back towards Sitting Area"
            ),

            (
                "Buddha Statue", "Thiruvalluvar Statue",
                "Walk towards Thiruvalluvar Statue",
                "Walk back towards Buddha Statue"
            ),

            # Main Block junctions
            (
                "Main Block Entry", "Staff Junction",
                "Exit Main Block and walk towards Staff Junction",
                "Walk from Staff Junction to Main Block"
            ),

            (
                "Staff Junction", "Parking",
                "Walk towards Parking",
                "Walk back to Staff Junction"
            ),

            (
                "Staff Junction", "Central Junction",
                "Walk towards Central Junction",
                "Walk back to Staff Junction"
            ),

            (
                "Staff Junction", "Abdul Kalam Auditorium",
                "Walk towards Abdul Kalam Auditorium",
                "Walk back to Staff Junction"
            ),

            # CSE Lab Block
            (
                "Central Junction", "CSE Lab Block",
                "Walk towards CSE Lab Block",
                "Walk back to Central Junction"
            ),

            (
                "CSE Lab Block", "CSE Lab - First Floor",
                "Go to the first floor to reach CSE Lab",
                "Return from CSE Lab to CSE Lab Block entrance"
            ),

            (
                "CSE Lab Block", "Mech and Civil Classroom - Second Floor",
                "Go to the second floor for Mechanical and Civil classrooms",
                "Return to CSE Lab Block entrance"
            ),

            # Ganga Hall near CSE Lab Block
            (
                "CSE Lab Block", "Ganga Hall",
                "Walk towards nearby Ganga Hall",
                "Walk back towards CSE Lab Block"
            ),

            # Auditorium and toilet
            (
                "Ganga Hall", "Abdul Kalam Auditorium",
                "Walk towards Abdul Kalam Auditorium",
                "Walk back towards Ganga Hall"
            ),

            (
                "Central Junction", "Mens Toilet",
                "Walk towards Mens Toilet",
                "Walk back to Central Junction"
            ),

            # Ground and junctions
            (
                "Central Junction", "Ground",
                "Walk towards Ground",
                "Walk back to Central Junction"
            ),

            (
                "Ground", "Ground West Junction",
                "Walk towards Ground West Junction",
                "Return to Ground"
            ),

            (
                "Ground", "Ground East Junction",
                "Walk towards Ground East Junction",
                "Return to Ground"
            ),

            # West side
            (
                "Ground West Junction", "Foodie Canteen",
                "Walk towards Foodie Canteen",
                "Walk back to Ground West Junction"
            ),

            (
                "Ground West Junction", "No. 4 Canteen",
                "Walk towards No. 4 Canteen",
                "Walk back to Ground West Junction"
            ),

            # East side
            (
                "Ground East Junction", "M.D.S Canteen",
                "Walk towards M.D.S Canteen",
                "Walk back to Ground East Junction"
            ),

            (
                "Ground East Junction", "Swathi Xerox",
                "Walk towards Swathi Xerox",
                "Walk back to Ground East Junction"
            ),

            # First Year Block and Kurunji Hall
            (
                "Swathi Xerox", "First Year Block",
                "Walk towards First Year Block",
                "Walk back to Swathi Xerox"
            ),

            (
                "First Year Block", "Kurunji Hall",
                "Enter First Year Block to reach Kurunji Hall",
                "Return to First Year Block"
            ),

            # Hostels and other campus locations
            (
                "First Year Block", "Kurunji Mullai Malls",
                "Walk towards Kurunji Mullai Malls",
                "Walk back to First Year Block"
            ),

            (
                "Kurunji Mullai Malls", "Grill Chicken Canteen",
                "Walk towards Grill Chicken Canteen",
                "Walk back to Kurunji Mullai Malls"
            ),

            (
                "Grill Chicken Canteen", "Second Third Fourth Year Hostel",
                "Walk towards Second, Third and Fourth Year Hostel",
                "Walk back to Grill Chicken Canteen"
            ),

            (
                "Second Third Fourth Year Hostel", "First Year Hostel",
                "Walk towards First Year Hostel",
                "Walk back to Second, Third and Fourth Year Hostel"
            ),

            (
                "First Year Hostel", "Girls Hostel",
                "Walk towards Girls Hostel",
                "Walk back to First Year Hostel"
            ),

            (
                "Girls Hostel", "Aramudhu Canteen",
                "Walk towards Aramudhu Canteen",
                "Walk back to Girls Hostel"
            ),

            (
                "Aramudhu Canteen", "Polytechnic College",
                "Walk towards Polytechnic College",
                "Walk back to Aramudhu Canteen"
            ),

            # Exits
            (
                "Polytechnic College", "Exit 2",
                "Walk towards Exit 2",
                "Walk back to Polytechnic College"
            ),

            (
                "Exit 2", "South Junction",
                "Walk towards South Junction",
                "Walk back to Exit 2"
            ),

            (
                "South Junction", "Exit 1",
                "Walk towards Exit 1",
                "Walk back to South Junction"
            )
        ]

        for connection in connections:
            self.connect(*connection)

    def bfs_shortest_path(self, start, destination):

        queue = deque([start])
        visited = {start}
        parent = {start: None}
        instruction_from_parent = {}

        while queue:
            current = queue.popleft()

            if current == destination:
                break

            for edge in self.graph.get(current, []):

                next_location = edge["destination"]

                if next_location not in visited:
                    visited.add(next_location)
                    parent[next_location] = current
                    instruction_from_parent[next_location] = (
                        edge["instruction"]
                    )
                    queue.append(next_location)

        if destination not in parent:
            return None

        route = []
        current = destination

        while current is not None:
            route.append({
                "location": current,
                "instruction": instruction_from_parent.get(
                    current, ""
                )
            })
            current = parent[current]

        route.reverse()
        return route

    
    def navigate(self, start, destination):

        location_map = {
            location.lower(): location
            for location in self.locations
        }

        aliases = {
            "cse classroom": "CSE Classroom - Main Block",
            "ai ml classroom": "AI ML Classroom - Main Block",
            "it classroom": "IT Classroom - Main Block",
            "ece classroom": "ECE Classroom - Main Block",
            "eee classroom": "EEE Classroom - Main Block",
            "e&i classroom": "E&I Classroom - Main Block",
            "cse lab": "CSE Lab - First Floor",
            "cse lab first floor": "CSE Lab - First Floor",
            "ganga hall": "Ganga Hall",
            "kurunji hall": "Kurunji Hall"
        }

        start_key = start.strip().lower()
        destination_key = destination.strip().lower()

        start = location_map.get(
            start_key,
            aliases.get(start_key)
        )

        destination = location_map.get(
            destination_key,
            aliases.get(destination_key)
        )

        if start is None:
            return {
                "success": False,
                "message": "Invalid starting location.",
                "available_locations": self.locations
            }

        if destination is None:
            return {
                "success": False,
                "message": "Invalid destination.",
                "available_locations": self.locations
            }

        if start == destination:
            return {
                "success": True,
                "message": f"You are already at {start}.",
                "start": start,
                "destination": destination,
                "route": [],
                "total_steps": 0
            }

        route = self.bfs_shortest_path(start, destination)

        if route is None:
            return {
                "success": False,
                "message": "No walking route is available between these locations."
            }

        return {
            "success": True,
            "message": "Walking route found.",
            "start": start,
            "destination": destination,
            "route": route,
            "total_steps": len(route) - 1,
            "walking_only": True
        }

    def run(self, start, destination):
        return self.navigate(start, destination)
