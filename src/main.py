from pathlib import Path

import yaml


def load_courses():
    project_root = Path(__file__).resolve().parent.parent
    courses_file = project_root / "config" / "courses.yaml"

    with open(courses_file, "r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    return data["courses"]


def main():
    courses = load_courses()

    print("Nova AI - Active Courses")
    print("=" * 30)

    active_courses = 0

    for course in courses:
        if course.get("active", False):
            print(f"- {course['name']} ({course['short_name']})")
            active_courses += 1

    print()
    print(f"Total active courses: {active_courses}")


if __name__ == "__main__":
    main()