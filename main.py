import json
import xml.etree.ElementTree as ET
from datetime import datetime
import os

class SystemError(Exception):
    pass

class User:
    def __init__(self, user_id, name, email, password):
        if not (isinstance(name, str) and isinstance(email, str) and isinstance(password, str) and all([name, email, password])):
            raise SystemError("User name, email, and password must be non-empty strings.")
        
        self.id = user_id
        self.name = name
        self.email = email
        self.__password = password
        self.registration_date = datetime.now().strftime("%Y-%m-%d")

    def __str__(self):
        return f"[{self.__class__.__name__} ID:{self.id}] {self.name}, Email: {self.email}"

    def check_password(self, input_password):
        return self.__password == input_password
    
    def get_data_for_save(self):
        data = self.__dict__.copy()
        data['type'] = self.__class__.__name__
        data.pop('_User__password', None) 
        return data

class Student(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password)
        self.enrolled_courses = []
        self.grades = {}

    def enroll_course(self, course_id):
        if course_id in self.enrolled_courses:
            raise SystemError(f"Student {self.name} is already enrolled in course ID:{course_id}.")
        
        self.enrolled_courses.append(course_id)
        print(f"Enrollment successful for course ID:{course_id}.")
    
    def get_data_for_save(self):
        data = super().get_data_for_save()
        data['enrolled_courses'] = self.enrolled_courses
        data['grades'] = self.grades
        return data

class Instructor(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password)
        self.taught_courses = []
        self.years_of_experience = 0
    
    def create_course(self, course):
        print(f"Course '{course.title}' created by {self.name}.")
        self.taught_courses.append(course.id)

class Administrator(User):
    def __init__(self, user_id, name, email, password):
        super().__init__(user_id, name, email, password)

    def manage_users(self):
        print("Administrative function: managing system users.")

class Course:
    def __init__(self, course_id, title, description, instructor_id):
        self.id = course_id
        self.title = title
        self.description = description
        self.instructor_id = instructor_id
        self.modules = []
    
    def get_data_for_save(self):
        return self.__dict__.copy()

class Module:
    def __init__(self, module_id, title, description):
        self.id = module_id
        self.title = title
        self.description = description
        self.materials = []

class CourseMaterial:
    def __init__(self, material_id, title, material_type, content_link):
        self.id = material_id
        self.title = title
        self.material_type = material_type 
        self.content_link = content_link 

class Assignment:
    def __init__(self, task_id, title, max_score):
        self.id = task_id
        self.title = title
        self.max_score = max_score

class Submission:
    def __init__(self, submission_id, student_id, assignment_id, submission_file):
        self.id = submission_id
        self.student_id = student_id
        self.assignment_id = assignment_id
        self.submission_file = submission_file
        self.received_score = None

class OnlinePlatform:
    def __init__(self):
        self.users = {}       
        self.courses = {}     
        self.next_user_id = 1
        self.next_course_id = 1

    def add_user(self, user):
        user.id = self.next_user_id
        self.users[self.next_user_id] = user
        self.next_user_id += 1
        return user.id

    def add_course(self, course):
        course.id = self.next_course_id
        self.courses[self.next_course_id] = course
        self.next_course_id += 1
        return course.id

    def save_to_json(self, filename="data.json"):
        data = {
            "users": [u.get_data_for_save() for u in self.users.values()],
            "courses": [c.get_data_for_save() for c in self.courses.values()],
            "next_user_id": self.next_user_id,
            "next_course_id": self.next_course_id
        }
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print(f"\nData successfully saved to {filename} (JSON).")
        except IOError as e:
            print(f"Error writing JSON file: {e}")

    def load_from_json(self, filename="data.json"):
        if not os.path.exists(filename):
            print(f"File {filename} not found. Starting with a clean system.")
            return

        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.users = {}
            self.courses = {}

            for user_data in data.get("users", []):
                user_type = user_data.pop('type', 'User')
                cls = globals().get(user_type, User) 
                
                user_data['password'] = 'temp_pass' 
                
                user_obj = cls(user_data['id'], user_data['name'], user_data['email'], user_data['password'])
                user_obj.__dict__.update(user_data) 
                self.users[user_obj.id] = user_obj
            
            for course_data in data.get("courses", []):
                course_obj = Course(course_data.pop('id'), course_data.pop('title'), course_data.pop('description'), course_data.pop('instructor_id'))
                course_obj.__dict__.update(course_data)
                self.courses[course_obj.id] = course_obj

            self.next_user_id = data.get("next_user_id", 1)
            self.next_course_id = data.get("next_course_id", 1)
            
            print(f"Data successfully loaded from {filename} (JSON).")
        except (IOError, json.JSONDecodeError, KeyError) as e:
            print(f"Error loading JSON file: {e}. Data not loaded.")
            self.__init__()

    def save_to_xml(self, filename="data.xml"):
        root = ET.Element("OnlinePlatform")
        users_elem = ET.SubElement(root, "Users")
        for u in self.users.values():
            user_elem = ET.SubElement(users_elem, u.__class__.__name__, id=str(u.id))
            ET.SubElement(user_elem, "Name").text = u.name
            ET.SubElement(user_elem, "Email").text = u.email
            if isinstance(u, Student):
                ET.SubElement(user_elem, "Courses").text = ",".join(map(str, u.enrolled_courses))

        courses_elem = ET.SubElement(root, "Courses")
        for c in self.courses.values():
            course_elem = ET.SubElement(courses_elem, "Course", id=str(c.id))
            ET.SubElement(course_elem, "Title").text = c.title
        
        tree = ET.ElementTree(root)
        try:
            tree.write(filename, encoding='utf-8', xml_declaration=True)
            print(f"Data successfully saved to {filename} (XML).")
        except IOError as e:
            print(f"Error writing XML file: {e}")

def main():
    platform = OnlinePlatform()
    platform.load_from_json()

    admin = Administrator(0, "System Admin", "admin@edu.com", "root")
    student1 = Student(0, "Student A", "a@mail.com", "passA")
    instructor1 = Instructor(0, "Instructor B", "b@mail.com", "passB")

    platform.add_user(admin)
    platform.add_user(student1)
    platform.add_user(instructor1)

    course1 = Course(0, "OOP in Python", "Basics of Object-Oriented Programming", instructor1.id)
    course2 = Course(0, "Web Development", "Databases and Frameworks", instructor1.id)
    
    platform.add_course(course1)
    platform.add_course(course2)
    
    try:
        student1.enroll_course(course1.id)
    except SystemError as e:
        print(f"System Error: {e}")

    while True:
        print("\n" + "="*40)
        print("ONLINE LEARNING SYSTEM MENU")
        print("1. Show all users")
        print("2. Show all courses")
        print("3. Enroll student in course (Exception Test)")
        print("4. Save data (JSON)")
        print("5. Load data (JSON)")
        print("6. Save data (XML)")
        print("0. Exit")
        print("="*40)

        choice = input("Select action: ")

        try:
            if choice == '1':
                print("\n--- Users ---")
                if not platform.users:
                    print("List is empty.")
                    continue
                for user in platform.users.values():
                    print(user)

            elif choice == '2':
                print("\n--- Courses ---")
                if not platform.courses:
                    print("List is empty.")
                    continue
                for course in platform.courses.values():
                    print(f"[Course ID:{course.id}] {course.title}, Instructor ID: {course.instructor_id}")

            elif choice == '3':
                try:
                    student_id = int(input("Enter Student ID (e.g., 2): "))
                    course_id = int(input("Enter Course ID for enrollment (e.g., 1): "))
                    
                    student_obj = platform.users.get(student_id)
                    
                    if not student_obj or not isinstance(student_obj, Student):
                        raise SystemError("User with this ID is not a Student or does not exist.")
                    
                    if course_id not in platform.courses:
                        raise SystemError(f"Course with ID {course_id} does not exist.")
                    
                    student_obj.enroll_course(course_id)
                    
                except ValueError:
                    print("Input Error: ID must be a number.")
                except SystemError as e:
                    print(f"System Error: {e}")
                except Exception as e:
                    print(f"Unexpected Error: {e}")

            elif choice == '4':
                platform.save_to_json()

            elif choice == '5':
                platform.load_from_json()

            elif choice == '6':
                platform.save_to_xml()

            elif choice == '0':
                platform.save_to_json()
                print("Exiting program.")
                break

            else:
                print("Invalid choice. Please try again.")

        except ValueError:
            print("Input Error: Please enter a number corresponding to the menu item.")
        except Exception as e:
            print(f"Critical program error: {e}")

if __name__ == "__main__":
    main()