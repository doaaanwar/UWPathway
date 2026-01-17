from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path("predictionForm/", views.predictionForm, name="predictionForm"),
    path("prediction/<int:pk>", views.prediction, name="prediction"),
    path("predictionResult/", views.predictionResult, name="getPredictions"),
    path("predictionSimilarityResult/", views.predictionResult, name="getPredictionsBySimilaritySBertOrderByAvg"),
    path("predictions/", views.getPrediction, name="predictions"),
    path("userProfile/", views.userProfile, name="userProfile"),
    path("questionnaire/",views.questionnaireStart, name="questionnaireStart"),
    path("question1UG/",views.question1Undergrade, name="question1Undergrade"),
    path("question2UG/", views.question2Undergrade, name="question2Undergrade"),
    path("question3UG/", views.question3Undergrade, name="question3Undergrade"),
    path("question4UG/", views.question4Undergrade, name="question4Undergrade"),
    path("question5UG/", views.question5Undergrade, name="question5Undergrade"),
    path("question1G/", views.question1Grade, name="question1Grade"),
    path("question2G/", views.question2Grade, name="question2Grade"),
    path("question3G/", views.question3Grade, name="question3Grade"),
    path("question4G/", views.question4Grade, name="question4Grade"),
    path('home/', views.HomePage,name="home"),
    path('/insert_details', views.insert, name="insert"),
    path('/update_details', views.update_details, name="update_details"),
    path('/delete_details', views.delete_details, name="delete_details"),
]
