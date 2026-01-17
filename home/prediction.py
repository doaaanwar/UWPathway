import networkx as nx
from django import forms
import os
import pandas as pd
import numpy
import pickle
import requests
import gdown
from django.contrib.auth.decorators import permission_required, login_required
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_protect

GRAPH_PATH = "/tmp/mydata/complete_credit_graph.gpickle"
_GRAPH = None
G = None

def get_course_prereq_num(edges, course, count):
    edgeList = G.edges(course, data=True)
    for u, edge, d in edgeList:
        if "prereq" in d:
            if edge in edges:
                count = count
            else:
                edges.append(edge)
                count = count + 1
                count = get_course_prereq_num(edges, edge, count)
    return count



def getGraphData():
    scheduled = []
    global prereq_count
    global prereq_count_scheduled


    d = nx.get_node_attributes(G, 'subject')
    for key, v in d.items():
        year = 0
        program = ""
        edges = []
        count = get_course_prereq_num(edges, key, 0)
        keyedges = G.edges(key, data=True)
        Terms = []
        for u, edge, d in keyedges:
            if "type" in d:
                Terms.append(edge)
        if Terms:
            year = min(Terms)
        else:
            year = "not scheduled"
        prereq_count.append([key, count, year, program])
    prereq_count = pd.DataFrame(prereq_count)
    prereq_count.columns = ['Subject', 'Interesting', 'Scheduled','Program']
    prereq_count = prereq_count.sort_values(by='Interesting', ascending=False)
    print(prereq_count[prereq_count['Subject'] == 'CS350'])
    print(prereq_count[prereq_count['Scheduled'] != "not scheduled"])

def get_coure_antireq_fun(course):
    if 'anti_func' in G.nodes[course]:
        stringtoreturn = "return " + str(G.nodes[course]['anti_func'])
        return stringtoreturn
    else:
        return "return 1"

def get_course_prereq_func(course):
    if 'prereq_func' in G.nodes[course.strip()]:
        if G.nodes[course.strip()]['prereq_func'] == "return bool(true)":
            return "bool(True)"
        else:
            return G.nodes[course.strip()]['prereq_func']
    else:
        return "return 0"




@login_required
@csrf_protect
def getPredictions(request, courses_var, programs_var,level_var):
    get_graph()
    recommend_by_similarity = getPredictionsBySimilaritySBert(request, courses_var, programs_var, level_var)
    prediction_by_similarity_list = recommend_by_similarity.sort_values(by='Similarity', ascending=False)
    prediction_by_similarity_list = prediction_by_similarity_list[prediction_by_similarity_list['Elligible'] == 1]
    prediction_list = getPredictionsByInterestingness(request, courses_var, programs_var, level_var)
    return prediction_list, prediction_by_similarity_list.head(10)


def getPredictionsByInterestingness(request, courses_var, programs_var,level_var):
    global courses
    global programs
    courses = courses_var
    programs = programs_var
    global program
    global faculty
    global level
    global grade
    global degree
    global instructor_consent
    global course
    global IntroductoryStatisticsCourse
    global percent
    global minor
    ex_locals = {}
    global student_ranked_list
    level = level_var
    global prereq_count
    faculty = ""
    ranked_list = prereq_count

    student_ranked_list = []
    check = 0
    countError = 0
    for index, row in ranked_list.iterrows():
        check = 0
        course = row['Subject']
        program = programs
        codestring2 = get_course_prereq_func(course)
        codestring = """
def check_course_prereq_func():
    """ + codestring2 + """
check = check_course_prereq_func() 
    """
        if course == 'MATH217':
            codestring = """
def check_course_prereq_func():
    return bool("MATH118" in courses)

check = check_course_prereq_func()
    """

        try:
            if row['Subject'] in courses:
                student_ranked_list.append(
                    [row['Subject'], row['Interesting'], row['Scheduled'], 2, row['Program'], codestring2])
            else:

                exec(codestring, None, ex_locals)

                keyedges = G.edges(row['Subject'], data=True)
                interesting = row['Interesting']

                terms = []
                for u, edge, d in keyedges:
                   if "prereq" in d:
                        if edge in courses:

                            interesting = interesting + 100

                   if "program" in d:
                        if edge == program:
                            interesting = interesting + 1000

                   if "type" in d:
                       terms.append(edge)
                if terms:
                    term = min(terms)
                else:
                    term = "not scheduled"
                student_ranked_list.append(
                    [row['Subject'],interesting, term, ex_locals['check'], row['Program'],
                     codestring2])

        except Exception as error:
            print("this error")
            print(error)
            print(codestring2)
            countError = countError + 1
            student_ranked_list.append(
                [row['Subject'], row['Interesting'], row['Scheduled'], 3, row['Program'], codestring2])

    prediction_list = pd.DataFrame(student_ranked_list)
    prediction_list.columns = ['Subject', 'Interesting', 'Scheduled', 'Elligible', 'Program', 'Func']

    print(prediction_list[prediction_list['Scheduled'] != 'not scheduled'])
    prediction_list = prediction_list[prediction_list['Elligible'] == 1]
    prediction_list = prediction_list.sort_values(by='Interesting', ascending=False)
    print("count error")
    print(countError)
    return prediction_list.head(20)


def getPredictionsBySimilaritySBertOrderByMax(request, courses_var, programs_var,level_var):
    recommend_by_similarity = getPredictionsBySimilaritySBert(request, courses_var, programs_var, level_var)
    prediction_list = recommend_by_similarity.sort_values(by='Similarity', ascending=False)
    prediction_list = prediction_list[prediction_list['Elligible'] == 1]
    return prediction_list.head(10)


def getPredictionsBySimilaritySBertOrderByAvg(request, courses_var, programs_var,level_var):
    recommend_by_similarity = getPredictionsBySimilaritySBert(request, courses_var, programs_var, level_var)
    prediction_list = recommend_by_similarity.sort_values(by='Average', ascending=False)
    prediction_list = prediction_list[prediction_list['Elligible'] == 1]
    return prediction_list.head(10) ,


def getPredictionsBySimilaritySBert(request, courses_var, programs_var,level_var):
    global courses
    global programs
    courses = courses_var
    programs = programs_var
    global program
    global faculty
    global level
    global grade
    global degree
    global instructor_consent
    global course
    global IntroductoryStatisticsCourse
    global percent
    global minor
    ex_locals = {}
    global student_ranked_list
    level = level_var
    global prereq_count
    faculty = ""
    ranked_list = prereq_count

    student_ranked_list = []
    check = 0

    program = programs
    recommend_by_similarity = []

    print("this is ranked list")
    print(ranked_list)
    for index, row in ranked_list.iterrows():
        check = 0
        course = row['Subject']

        year = ""
        keyedges = G.edges(course, data=True)
        similar_with = course
        similarity = 0.0
        sum_similarity = 0.0
        count = len(courses)

        codestring2 = get_course_prereq_func(course)

        codestring = """
def check_course_prereq_func():
    """ + codestring2 + """
check = check_course_prereq_func() 
    """
        terms = []
        try:

            exec(codestring, None, ex_locals)
            for u, edge, d in keyedges:
                for item in courses:
                    if "similarity" in d and edge == item and course != item:
                        sum_similarity = sum_similarity + d['similarity']
                        # count = count + 1
                        if d['similarity'] > similarity:
                            similar_with = item
                            similarity = d['similarity']

            year = row["Scheduled"]
            if 'name' in G.nodes[course.strip()] and 'name' in G.nodes[similar_with.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append([course, similarity, sum_similarity, similarity * 100,similar_with, ex_locals['check'], year, program, codestring2,G.nodes[course.strip()]['name'], G.nodes[similar_with.strip()]['name']])
            elif 'name' in G.nodes[course.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append([course, similarity, sum_similarity,similarity * 100, similar_with, ex_locals['check'], year, program, codestring2,G.nodes[course.strip()]['name'], ''])
            elif 'name' in G.nodes[similar_with.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append([course, similarity, sum_similarity, similarity * 100,similar_with, ex_locals['check'], year, program, codestring2,'', G.nodes[similar_with.strip()]['name']])
            else:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append([course, similarity, sum_similarity, similarity * 100,similar_with, ex_locals['check'], year, program, codestring2,'', ''])
        except Exception as error:

            for u, edge, d in keyedges:
                for item in courses:
                    if "similarity" in d and edge == item and course != item:
                        sum_similarity = sum_similarity + d['similarity']
                        # count = count + 1
                        if d['similarity'] > similarity:
                            similar_with = item
                            similarity = d['similarity']
            year = row["Scheduled"]
            if 'name' in G.nodes[course.strip()] and 'name' in G.nodes[similar_with.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append(
                    [course, similarity, sum_similarity,sum_similarity * 100, similar_with, 3, year, program,
                     codestring2, G.nodes[course.strip()]['name'], G.nodes[similar_with.strip()]['name']])
            elif 'name' in G.nodes[course.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append(
                    [course, similarity, sum_similarity, similarity * 100, similar_with, 3, year, program,
                     codestring2, G.nodes[course.strip()]['name'], ''])
            elif 'name' in G.nodes[similar_with.strip()]:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append(
                    [course, similarity, sum_similarity,similarity * 100, similar_with, 3, year, program,
                     codestring2, '', G.nodes[similar_with.strip()]['name']])
            else:
                if sum_similarity != 0:
                    sum_similarity = sum_similarity / count
                else:
                    sum_similarity = 0
                recommend_by_similarity.append(
                    [course, similarity, sum_similarity,similarity * 100, similar_with,3, year, program,
                     codestring2, '', ''])

    recommend_by_similarity = pd.DataFrame(recommend_by_similarity)
    recommend_by_similarity.columns = ['Subject', 'Similarity', 'Average', 'similarity_pct','Similaritywith', 'Elligible', 'Year',
                                   'Program', 'Func', 'Description', 'SimilarityDescription']
    print("this similarity")
    print(recommend_by_similarity)
    return recommend_by_similarity



class PredictionForm(forms.Form):
    renewal_date = forms.DateField(help_text="Enter a date between now and 4 weeks (default 3).")



#Use this code when it is deployed to the server and have setup a deploy job to download the graph once deployed to the srever

GRAPH_PATH = "/tmp/mydata/complete_credit_graph.gpickle"
def get_graph():
    global G
    if G is None:
        if not os.path.exists(GRAPH_PATH):
            raise FileNotFoundError(f"Graph file not found: {GRAPH_PATH}")
        with open(GRAPH_PATH, "rb") as f:
            G = pickle.load(f)
            getGraphData()
    return G
########################################

#Use this code when it is deployed when you run it locally and have the graph saved in local machine

#here = os.path.dirname(__file__)
#with open(os.path.join(here, GRAPH_PATH), 'rb') as f:
#    G = pickle.load(f)
#getGraphData()

##########################################


prereq_count_scheduled = []
prereq_count = []
student_ranked_list = []
all_student_ranked_list = []
prereq_func = []
minor = ""
major = ""
level = "2A"
grade = 90
degree = ""
instructor_consent = False
course = ''
IntroductoryStatisticsCourse = False
percent = 0
courses_F19 = ""
topics = ""






