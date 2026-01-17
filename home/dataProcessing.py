import csv, math, os
import networkx as nx
import pandas as pd
#import crt.models as db

def get_majors(here):
    orgs = []
    with open(os.path.join(here,"data/organization.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            orgs.append((row[1],row[2]))
    orgs = sorted(orgs,key = lambda x: x[1]) #Sort the list alphabetically
    orgs.insert(0,("Select your major","Select your major")) #Default option, added for the prediction form in prediction.py
    return orgs


#Loads organization data from organization.csv. Data structure: [(orgID,orgName),(orgID,orgName),...]
def get_organizations(here):
    orgs = []
    with open(os.path.join(here,"data/organization.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            orgs.append((row[1],row[2]))
    orgs = sorted(orgs,key = lambda x: x[1]) #Sort the list alphabetically
    orgs.insert(0,("Select your organization","Select your organization")) #Default option, added for the prediction form in prediction.py
    return orgs

#Loads course data from courses.csv. Data structure: {courseID:courseName,courseID:courseName,...}
def get_courses(here):
    courses = {}
    with open(os.path.join(here,"data/courses.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            courses[int(row[1])] = row[2]

    return courses

#Loads position data from position.csv. Data structure: [(positionID,positionName),(positionID,positionName),...]
def get_position(here):
    positions = []
    with open(os.path.join(here,"data/position.csv"), encoding='utf-8') as csvDataFile:
        csvReader = csv.reader(csvDataFile)
        for row in csvReader:
            positions.append((row[1], row[2]))
    positions = sorted(positions,key = lambda x: x[1]) #Sort the list alphabetically
    positions.insert(0,("Select your position","Select your position")) #Default option, added for the prediction form in prediction.py
    return positions

#This function is called in three ways:
#   username=SOMEUSERNAME, data=None -> Used to attempt to prefill the data if the user is logged in when they enter the prediction form page
#   username=SOMEUSERNAME, data=[employerID,positionID] -> used to find the user when they submit the form with their username 
#   username=None, data=[email,firstname,lastname,employer,position] -> used to find the user when they submit the form with their email, first name, and last name
def get_student_info(username=None,data=None):
    if data != None:
        if len(data) == 5:
            for pair in myOrgs: #search through employers to find the name that matches the ID
                if pair[0] == data[3]:
                    employerName = pair[1]
                    break
            for pair in myPositions: #search through positions to find the name that matches the ID
                if pair[0] == data[4]:
                    positionName = pair[1]
                    break
        else: #len(data) == 2:
            for pair in myOrgs:
                if pair[0] == data[0]:
                    employerName = pair[1]
                    break
            for pair in myPositions:
                if pair[0] == data[1]:
                    positionName = pair[1]
                    break

    if not username:
        student = db.getStudentByProperties(data[0],data[1],data[2],employerName,positionName)
        if not student: 
            student = { #default configuration using form data if user is not found
                "UserID": None,
                "PersonID": None,
                "FirstName": data[1],
                "LastName": data[2],
                "eMail": data[0],
                "employer": employerName,
                "employerID": data[3],
                "position": positionName,
                "positionID": data[4],
            }
            return student
    else:
        student = db.getStudentByUsername(username)
        if not student:
            student = { #default configuration using form data if user is not found
                "UserID": username,
                "PersonID": None,
                "FirstName": None,
                "LastName": None,
                "eMail": None,
                "employerID": "Select your organization",
                "positionID": "Select your position"
            }
            if data != None:
                student["employer"] = employerName
                student["position"] = positionName
                student["employerID"] = data[0]
                student["positionID"] = data[1]

            return student

    #format student data to make it more uniform
    for item in student:
        if student[item] != None:
            if student[item] == "" or student[item] == "None":
                student[item] = None
            else:
                student[item] = str(student[item])
    
    student["PersonID"] = student["PersonID"].upper() #This is the format that is seen in the graph

    #Search through graph to find user by ID. If user is found, position is overwritten with graph position data, because it is more 
    #likely to be found in the position list.
    for node in G.nodes(data=True): 
        if "position" in node[1] and "oldID" in node[1] and node[1]["position"] != "" and node[1]["oldID"] == student["PersonID"]:
            student["position"] = node[1]["position"]
            break
    
    #Try to find the employer in the list to get the matching ID, if no match is found, then it is set to the default.
    if student["employer"] != None:
        employer = student["employer"].lower() #This is the format that is seen in the csv file
        found = False
        for pair in myOrgs: 
            if pair[1].lower() == employer:
                student["employerID"] = pair[0]
                found = True
                break
        if not found: 
           student["employerID"] = "Select your organization"
    else:
        student["employerID"] = "Select your organization"

    #Try to find the position in the list to get the matching ID, if no match is found, then it is set to the default.
    if student["position"] != None:
        position = student["position"].lower().replace(" ","_") #This is the format that is seen in the csv file
        found = False
        for pair in myPositions:
            if pair[1] == position:
                student["positionID"] = pair[0]
                found = True
                break
        if not found:
           student["positionID"] = "Select your position"
    else:
        student["positionID"] = "Select your position"
    
    #In the case of finding a user with incomplete employer/position data or a position/employer not in the lists,
    #replace those fields with the data we got from the form.
    if data != None:
        if len(data) == 2:
            if student["employerID"] == "Select your organization":
                student["employerID"] = data[0]
                student["employer"] = employerName
            if student["positionID"] == "Select your position":
                student["positionID"] = data[1]
                student["position"] = positionName
        else: #len(data) == 5:
            if student["employerID"] == "Select your organization":
                student["employerID"] = data[3]
                student["employer"] = employerName
            if student["positionID"] == "Select your position":
                student["positionID"] = data[4]
                student["position"] = positionName

    return student

#convert this to return the list of edges between the input student and all courses
def get_student_courses_ebunch(studentId):
    edge_list = []

    edge_list = [(studentId, c) for c in myCourses.keys()]
    return edge_list


# create function here that get the list returned from get_ebunch and run the link prediction algorithm and retrun the array of values
# ordered descending to get the top 10 course from it
def get_prediction(studentId, orgId, posId):
    # add student - org edge

    orgId = int(orgId)
    posId = int(posId)
    G.add_edge(studentId, orgId)

    # add student - position edge
    G.add_edge(studentId, posId)

    # add co-worker edge
    for n in G.neighbors(orgId):
        G.add_edge(studentId, n)

    top_courses = []
    predsAA = pd.DataFrame(list(nx.adamic_adar_index(G, ebunch=get_student_courses_ebunch(studentId))))
    predsAA.columns = ['u', 'v', 'p']
    predsAA = predsAA.sort_values(['p'], ascending=False).head(n=10)
    
    top_courses = list(predsAA.v)
    top_preds = list(predsAA.p)
    
    top_course_names = []
    
    for i in range(0,10):
        top_course_names.insert(i,(myCourses[top_courses[i]],math.ceil(top_preds[i])) )

    return top_course_names

here = os.path.dirname(__file__)

# Global Variables - loaded from files once.
myOrgs = get_organizations(here) 
myPositions = get_position(here)
myCourses = get_courses(here)

myMajor = get_majors(here)
G = nx.read_gpickle(os.path.join(here,"data/complete_graph_withMoreEdges_intIds.gpickle"))


