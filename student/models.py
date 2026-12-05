from django.db import models


class Student(models.Model):
    registration_number = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=15)
    course = models.CharField(max_length=100)

    def __str__(self):
        return self.registration_number + " - " + self.full_name