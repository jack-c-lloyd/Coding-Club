from django.db import models
from django.contrib.auth.models import User
from datetime import date
import random

class Passcode(models.Model):
	date = models.DateField(primary_key=True)
	code = models.CharField(max_length=4)

	@staticmethod
	def generate() -> str:
		return str(random.randint(1000, 9999))

	@staticmethod
	def get_or_create_today():
		today = date.today()
		passcode, _ = Passcode.objects.get_or_create(
			date=today,
			defaults={ 'code': Passcode.generate() }
		)
		return passcode

	def __str__(self):
		return f"{self.date}: {self.code}"

class Register(models.Model):
	user = models.ForeignKey(User, on_delete=models.CASCADE)
	date = models.DateField()

	class Meta:
		unique_together = ('user', 'date')

	def __str__(self):
		return f"{self.user.username} on {self.date}"

