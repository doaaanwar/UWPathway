from django.db import models
from django.contrib.auth.models import User, UserManager
from django.db.models.signals import post_save
from django.dispatch import receiver


# Create your models here.
class Greeting(models.Model):
    when = models.DateTimeField("date created", auto_now_add=True)

class Course(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=500)
    #subject_code = models.CharField(max_length=500)
    #catalog_code = models.CharField(max_length=500)
    #topic_code = models.CharField(max_length=500)

class UserProfile(models.Model):
    user = models.OneToOneField(User, unique=True, related_name='profile',on_delete=models.CASCADE)
    id = models.AutoField(primary_key=True)
    grade = models.CharField(max_length=500)
    program = models.CharField(max_length=500)
    programs = models.CharField(max_length=1000)
    level = models.CharField(max_length=10)
    major = models.CharField(max_length=5000)
    minor = models.CharField(max_length=5000)



class StudentCourses(models.Model):

    id = models.AutoField(primary_key=True)
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    course = models.ManyToManyField(Course)


@receiver(post_save, sender=User)
def update_user_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)




#when = models.DateTimeField("date created", auto_now_add=True)
#subject_id = models.PositiveIntegerField(primary_key=True, db_column='subject_id')
#name = models.CharField(max_length=255)
#max_marks = models.PositiveIntegerField()



