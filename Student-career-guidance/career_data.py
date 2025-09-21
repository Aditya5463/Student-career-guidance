# project/career_data.py

# This dictionary serves as a mock database for detailed career information.
# In a larger, production-level application, this data would likely be stored in a dedicated database table
# or fetched from an external API for real-time accuracy.
# Each key is a career name that should precisely match the output from the machine learning model's label encoder.
CAREER_DETAILS = {
    "Software Developer": {
        "description": "Software Developers are the creative and analytical minds behind computer programs. They design, develop, test, and maintain software applications to meet user and client needs, writing clean and efficient code in various programming languages like Python, Java, and C++.",
        "day_in_life": "A typical day involves collaborating with a team in daily stand-up meetings to discuss progress, writing and debugging code for new features, conducting code reviews for peers to ensure quality, and documenting the development process. Problem-solving is a constant and core activity.",
        "avg_salary": "₹8,00,000 - ₹16,00,000 P.A.",
        "required_skills": ["Python, Java, or C++", "Data Structures & Algorithms", "Version Control (Git)", "SQL/NoSQL Databases", "API Development (REST)", "Problem-Solving"],
        "career_path": ["Junior Developer", "Mid-level/Senior Developer", "Tech Lead", "Engineering Manager"],
        "resources": [
            {"name": "freeCodeCamp: Full Curriculum", "url": "#"},
            {"name": "LeetCode for coding challenges", "url": "#"},
            {"name": "The Odin Project for web development", "url": "#"}
        ]
    },
    "Data Scientist": {
        "description": "Data Scientists are masters of data. They use a combination of advanced statistics, computer science, and business knowledge to extract meaningful insights from large, complex datasets. They build machine learning models to make predictions and help organizations make better, data-driven decisions.",
        "day_in_life": "The day often starts with defining a business problem and sourcing relevant data. It involves extensive data cleaning (wrangling), performing exploratory data analysis (EDA), building and validating predictive models, and finally, visualizing and presenting the crucial findings to stakeholders.",
        "avg_salary": "₹10,00,000 - ₹25,00,000 P.A.",
        "required_skills": ["Python or R", "Machine Learning (Scikit-learn, TensorFlow)", "Statistical Analysis", "SQL", "Data Visualization (Tableau, Matplotlib)", "Big Data Technologies (Spark)"],
        "career_path": ["Junior Data Scientist", "Data Scientist", "Senior Data Scientist", "Lead Data Scientist/AI Architect"],
        "resources": [
            {"name": "Kaggle: Learn and Compete", "url": "#"},
            {"name": "Coursera: Andrew Ng's Machine Learning Specialization", "url": "#"},
            {"name": "Towards Data Science on Medium", "url": "#"}
        ]
    },
    "Cyber Security Specialist": {
        "description": "Cyber Security Specialists are the digital guardians of an organization. They protect computer systems and networks from cyber threats, such as hacking, malware, and data breaches. They design and implement security measures, monitor for vulnerabilities, and respond to security incidents.",
        "day_in_life": "Daily tasks include monitoring network traffic for suspicious activity, performing vulnerability assessments and penetration tests, configuring firewalls and security software, developing security policies, and educating employees on best practices to prevent security breaches.",
        "avg_salary": "₹7,00,000 - ₹20,00,000 P.A.",
        "required_skills": ["Network Security", "Cryptography", "Ethical Hacking", "Intrusion Detection Systems", "Security Information and Event Management (SIEM)", "Python for scripting"],
        "career_path": ["Security Analyst", "Penetration Tester", "Security Engineer", "Chief Information Security Officer (CISO)"],
        "resources": [
            {"name": "Cybrary: Free Cyber Security Training", "url": "#"},
            {"name": "TryHackMe: Hands-on labs", "url": "#"},
            {"name": "CompTIA Security+ Certification", "url": "#"}
        ]
    },
    "Project Manager": {
        "description": "Project Managers are the ultimate organizers, responsible for planning, executing, and closing projects within a specific timeframe and budget. They lead teams, manage resources, and ensure that all project goals are met successfully.",
        "day_in_life": "A project manager's day is dynamic. It involves leading team meetings, updating project plans and timelines, communicating with stakeholders about progress and risks, managing budgets, and removing any obstacles that are blocking the team's progress.",
        "avg_salary": "₹9,00,000 - ₹18,00,000 P.A.",
        "required_skills": ["Agile & Scrum Methodologies", "Risk Management", "Budgeting", "Communication", "Leadership", "Project Management Tools (Jira, Asana)"],
        "career_path": ["Project Coordinator", "Project Manager", "Senior Project Manager", "Program Manager/Portfolio Manager"],
        "resources": [
            {"name": "Project Management Institute (PMI)", "url": "#"},
            {"name": "Google Project Management Certificate on Coursera", "url": "#"},
            {"name": "Atlassian's Agile Coach", "url": "#"}
        ]
    },
    "Network Administrator": {
        "description": "Network Administrators are responsible for the day-to-day operation of computer networks. They organize, install, and support an organization's computer systems, including local area networks (LANs), wide area networks (WANs), and other data communication systems.",
        "day_in_life": "A typical day includes monitoring network performance, troubleshooting network issues, installing and configuring routers and switches, managing network security, and ensuring all network users have the connectivity they need.",
        "avg_salary": "₹4,00,000 - ₹9,00,000 P.A.",
        "required_skills": ["Network Protocols (TCP/IP)", "Cisco iOS/Junos", "Firewall Management", "DNS/DHCP Configuration", "Problem-Solving"],
        "career_path": ["Junior Network Admin", "Network Administrator", "Senior Network Engineer", "Network Architect"],
        "resources": [
            {"name": "Cisco CCNA Certification", "url": "#"},
            {"name": "Professor Messer's CompTIA Network+ Training", "url": "#"}
        ]
    },
    "Business Analyst": {
        "description": "Business Analysts act as a bridge between the business side of an enterprise and the IT department. They analyze an organization's processes and systems, identify areas for improvement, and document business requirements for technical teams.",
        "day_in_life": "Daily work involves gathering requirements from stakeholders through interviews and workshops, creating detailed process flow diagrams and documentation, analyzing data to support business cases, and working closely with development teams to ensure solutions meet business needs.",
        "avg_salary": "₹6,00,000 - ₹15,00,000 P.A.",
        "required_skills": ["Business Process Modeling", "Requirements Gathering", "SQL", "Data Analysis", "Stakeholder Communication", "MS Visio"],
        "career_path": ["Junior BA", "Business Analyst", "Senior Business Analyst", "Product Manager"],
        "resources": [
            {"name": "International Institute of Business Analysis (IIBA)", "url": "#"},
            {"name": "Udemy: Business Analysis Fundamentals", "url": "#"}
        ]
    }
}

def get_career_details(career_name):
    """
    Fetches career details from the dictionary.
    Provides a default structure if the career name is not found,
    ensuring the application doesn't crash.
    """
    return CAREER_DETAILS.get(career_name, {
        "description": "Detailed information for this career is currently unavailable. We are constantly updating our database, so please check back later.",
        "day_in_life": "Information not available.",
        "avg_salary": "N/A",
        "required_skills": ["Information not available."],
        "career_path": ["Information not available."],
        "resources": []
    })
