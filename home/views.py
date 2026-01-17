from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt

from home.prediction import getPredictions
from home.prediction import *
from .forms import *
from home.models import Course, UserProfile, StudentCourses
import json

from django.http import JsonResponse

from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.contrib.auth import logout as django_logout
from django.conf import settings
from django.contrib.auth.decorators import login_required


# Create your views here.

def index(request):
    # Page from the theme
    return render(request, 'pages/index.html')


@login_required
def userProfile(request):
    user = {}
    #data = Course.objects.all()
    userDetail = UserProfile.objects.get(user=request.user)
    studentCourses, create = StudentCourses.objects.get_or_create(student=userDetail)
    if not create:
        data = studentCourses.course.all()
    else:
        data = None
    print(data)
    return render(request, "pages/userProfile.html", {"data": data})



@login_required
def questionnaireStart(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        grad = request.POST.get('grad')

        # userDetail = request.user.profile
        userDetail.grade = grad

        userDetail.save()
        if grad == "Undergrad Student":
            return redirect('question1Undergrade')
        elif grad == "Grad Student":
            return redirect('question1Grade')
        elif grad == "Professional":
            return redirect('predictionForm')
        else:
            # Default redirect if grad type doesn't match
            return redirect('question1Undergrade')
    else:
        context = {}
        context['form'] = QuestionnaireForm()
        context['form'].fields['grad'].initial  = userDetail.grade
        return render(request, "pages/questionnaire.html", context)
    # return render(request, "pages/questionnaire.html")


@login_required
def question1Undergrade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        program = request.POST['your_program']
        # messages.success(request, 'Data has been submitted')

        # userDetail = request.user.profile
        userDetail.program = program

        userDetail.save()
        return redirect('question2Undergrade')
    else:
        context = {}
        context['form'] = Question1UGForm()
        context['form'].fields['your_program'].initial = userDetail.program
        return render(request, "pages/question1_UG.html", context)
        # return render(request, "pages/questionnaire.html")


@login_required
def question2Undergrade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        major = request.POST['your_major']

        # userDetail = request.user.profile
        userDetail.major = major
        userDetail.save()
        # messages.success(request, 'Data has been submitted')
        return redirect('question3Undergrade')
    else:
        context = {}
        context['form'] = Question2UGForm()
        context['form'].fields['your_major'].initial = userDetail.major
        return render(request, "pages/question2_UG.html", context)
        # return render(request, "pages/questionnaire.html")


@login_required
def question3Undergrade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        minor = request.POST['your_minor']
        # userDetail = request.user
        # userDetail = request.user.profile
        userDetail.minor = minor
        userDetail.save()
        # messages.success(request, 'Data has been submitted')
        return redirect('question4Undergrade')
    else:
        context = {}
        context['form'] = Question3UGForm()
        context['form'].fields['your_minor'].initial = userDetail.minor
        return render(request, "pages/question3_UG.html", context)
        # return render(request, "pages/questionnaire.html")


@login_required
def question4Undergrade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        year = request.POST['your_year']

        # userDetail = request.user.profile
        userDetail.level = year
        userDetail.save()
        # messages.success(request, 'Data has been submitted')
        return redirect('userProfile')
    else:
        context = {}
        context['form'] = Question4UGForm()
        context['form'].fields['your_year'].initial = userDetail.level
        return render(request, "pages/question4_UG.html", context)
        # return render(request, "pages/questionnaire.html")


@login_required
def question5Undergrade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        credit = request.POST['your_credit']
        # userDetail = request.user.profile
        #userDetail.level = credit

        userDetail.save()
        # messages.success(request, 'Data has been submitted')
        return redirect('userProfile')
    else:
        context = {}
        context['form'] = Question5UGForm()
        context['form'].fields['your_credit'].initial = userDetail.level
        return render(request, "pages/question5_UG.html", context)
        # return render(request, "pages/questionnaire.html")

@login_required
def question1Grade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        program = request.POST['your_program']

        # userDetail = request.user.profile
        userDetail.program = program
        userDetail.save()
        # messages.success(request, 'Data has been submitted')
        return redirect('question2Grade')
    else:
        context = {}
        context['form'] = Question1GForm()
        context['form'].fields['your_program'].initial = userDetail.program
        return render(request, "pages/question1_G.html", context)
        # return render(request, "pages/questionnaire.html")


@login_required
def question2Grade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        major = request.POST['your_major']
        userDetail.major = major
        userDetail.save()
        return redirect('question3Grade')
    else:
        context = {}
        context['form'] = Question2GForm()
        context['form'].fields['your_major'].initial = userDetail.major
        return render(request, "pages/question2_G.html", context)


@login_required
def question3Grade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        job = request.POST.get('your_job', '')
        userDetail.minor = job  # Using minor field to store job/career path
        userDetail.save()
        return redirect('question4Grade')
    else:
        context = {}
        context['form'] = Question3GForm()
        context['form'].fields['your_job'].initial = userDetail.minor
        return render(request, "pages/question3_G.html", context)


@login_required
def question4Grade(request):
    userDetail, created = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        year = request.POST['your_year']
        userDetail.level = year
        userDetail.save()
        return redirect('predictionForm')
    else:
        context = {}
        context['form'] = Question4GForm()
        context['form'].fields['your_year'].initial = userDetail.level
        return render(request, "pages/question4_G.html", context)


@login_required
def predictionResult(request):
    # TODO parse courses and programs
    print(request.POST['your_courses'])
    predictions = getPredictions(request, request.POST['your_courses'], request.POST['your_programs'],
                                 request.POST['your_level'])
    print(predictions)
    return render(request, "pages/predictionResult.html", {"predictions": predictions})


@login_required
def getPrediction(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)

    predictions, predictionsBySimilarity = getPredictions(request, courselist, userDetail.program, userDetail.level)
    print(predictions)

    return render(request, "pages/predictionResult.html", {"predictions": predictions, "predictionsBySimilarity": predictionsBySimilarity ,'data': courses})


@login_required
def getPredictionByAISimilarity(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)
    predictions = getPredictionsBySimilarityOpenAi(request, courselist, userDetail.program, userDetail.level)
    print(predictions)
    return render(request, "pages/predictionAverageSResult.html", {"predictions": predictions,'data': courses})

@login_required
def getPredictionBySimilarity(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)
    predictions = getPredictionsBySimilaritySBertOrderByAvg(request, courselist, userDetail.program, userDetail.level)
    print(predictions)
    return render(request, "pages/predictionAverageSResult.html", {"predictions": predictions,'data': courses})


@login_required
def getPredictionBySimilarityOrderByMax(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)
    predictions = getPredictionsBySimilaritySBertOrderByMax(request, courselist, userDetail.program, userDetail.level)
    print(predictions)
    return render(request, "pages/predictionMaxSResult.html", {"predictions": predictions,'data': courses})


@login_required
def getPredictionBySimilarityAI(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)
    predictions = getPredictionsBySimilarityOpenAiOrderByAverage(request, courselist, userDetail.program, userDetail.level)
    print(predictions)
    return render(request, "pages/predictionAverageAIResult.html", {"predictions": predictions,'data': courses})


@login_required
def getPredictionBySimilarityMaxAI(request):
    # TODO parse courses and programs
    userDetail = UserProfile.objects.get(user=request.user)
    courses = StudentCourses.objects.get(student=userDetail).course.all()

    print(courses)
    courselist = []
    for course in courses:
        print(course.name)
        courselist.append(course.name)
    print(courselist)
    predictions = getPredictionsBySimilarityOpenAiOrderByMax(request, courselist, userDetail.program, userDetail.level)
    print(predictions)
    return render(request, "pages/predictionMaxAIResult.html", {"predictions": predictions,'data': courses})


@login_required
def predictionForm(request):
    userDetail = UserProfile.objects.get(user=request.user)
    if userDetail is not None:
        return redirect('predictions')
    return render(request, "pages/predictionForm.html")


def HomePage(request):
    userDetail = UserProfile.objects.get(user=request.user)
    studentCourses, create = StudentCourses.objects.get_or_create(student=userDetail)
    if not create:
        data = studentCourses.course.all()
    else:
        data = None

    print(data)
    return render(request, "pages/userProfile.html", {"data": data})


def prediction(request, pk):
    """View function for renewing a specific BookInstance by librarian."""
    book_instance = get_object_or_404(PredictionForm, pk=pk)

    # If this is a POST request then process the Form data
    if request.method == 'POST':

        # Create a form instance and populate it with data from the request (binding):
        form = PredictionForm(request.POST)

        # Check if the form is valid:
        if form.is_valid():
            # process the data in form.cleaned_data as required (here we just write it to the model due_back field)
            book_instance.due_back = form.cleaned_data['renewal_date']
            book_instance.save()

            # redirect to a new URL:
            return HttpResponseRedirect(reverse('all-borrowed'))

    # If this is a GET (or any other method) create the default form.
    else:
        proposed_renewal_date = datetime.date.today() + datetime.timedelta(weeks=3)
        form = PredictionForm(initial={'renewal_date': proposed_renewal_date})

    context = {
        'form': form,
        'book_instance': book_instance,

    }

    return render(request, 'pages/predictionResult.html', context)


@csrf_exempt
def insert(request):
    course_name = (request.POST.get("name") or "").strip().upper()
    if not course_name:
        return JsonResponse({"error": True, "errorMessage": "Course name is required."})

    profile = get_object_or_404(UserProfile, user=request.user)

    # Create course if it doesn't exist
    course, _ = Course.objects.get_or_create(name=course_name)

    # Ensure the student has a StudentCourses row
    sc, _ = StudentCourses.objects.get_or_create(student=profile)

    # Avoid duplicates in the many-to-many
    sc.course.add(course)

    return JsonResponse({"error": False, "id": course.id, "name": course.name})


@csrf_exempt
def update_details(request):
    print("request")
    print(request)
    data = request.POST.get("data")
    dict_data = json.loads(data)
    print("data")
    print(dict_data)
    userDetail = UserProfile.objects.get(user=request.user)


    try:

        for dic_single in dict_data:
            print(dic_single['First_Name'])
            details = Course.objects.get(id=dic_single['id'])
            studentCourse = StudentCourses.objects.get(student=userDetail, course=details)


            studentCourse.delete()
            #details.Name = dic_single['Name']
            details, created = Course.objects.get_or_create(name=dic_single['First_Name'])



            if details is not None:
                print(details)
            else:
                details = Course.objects.create(name=dic_single['First_Name'])
                print(details)
            studentCourse, created = StudentCourses.objects.get_or_create(student=userDetail)



            studentCourse.course.add(details)
            studentCourse.save()

        response_data = {"error": False, "errorMessage": "Updated Successfully"}
        return JsonResponse(response_data, safe=False)
    except:
        response_data = {"error": True, "errorMessage": "Failed to Update Data"}
        return JsonResponse(response_data, safe=False)


@csrf_exempt
def delete_details(request):
    course_id = request.POST.get("id")
    if not course_id:
        return JsonResponse({"error": True, "errorMessage": "Missing course id."})

    user_profile = get_object_or_404(UserProfile, user=request.user)
    sc = get_object_or_404(StudentCourses, student=user_profile)

    course = get_object_or_404(Course, id=course_id)

    # (Optional) check it's actually in the student's list
    if not sc.course.filter(id=course.id).exists():
        return JsonResponse({"error": True, "errorMessage": "Course not found in your list."})

    sc.course.remove(course)

    return JsonResponse({"error": False, "errorMessage": "Deleted Successfully"})


