from urllib.parse import urlencode

ROLES = {
    "Software Developer": "software-developer",
    "SDE": "sde",
    "Full Stack Developer": "full-stack-developer",
    "Frontend Developer": "frontend-developer",
    "Backend Developer": "backend-developer",
    "React Developer": "react-developer",
    "Node.js Developer": "node-js-developer",
    "Python Developer": "python-developer",
}


def search_links(role: str) -> list[tuple[str, str]]:
    if role not in ROLES:
        raise ValueError("Select one of the supported job roles.")

    base = f"https://www.naukri.com/{ROLES[role]}-jobs-in-india"
    searches = (
        ("India", role),
        ("Remote-focused", f"{role} remote"),
    )
    return [
        (
            label,
            f"{base}?{urlencode({'k': keywords, 'experience': '0', 'jobType': 'fulltime'})}",
        )
        for label, keywords in searches
    ]
