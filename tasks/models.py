from django.db import models

class Task(models.Model):

    class Status(models.TextChoices):
        OPEN = 'Open', 'Open'
        IN_PROGRESS = 'In progress', 'In progress'
        COMPLETED = 'Completed', 'Completed'
        CANCELED = 'Canceled', 'Canceled'
        ARCHIVED = 'Archived', 'Archived'
        
        
    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)

    
class Comment(models.Model):
    comment = models.TextField()
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="comments")
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    
class TaskTimer(models.Model):
    start_time = models.DateTimeField(auto_now_add=True)
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="timers")
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)

class TimeLog(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name="time_logs")
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    date = models.DateTimeField(auto_now_add=True)
    duration_minutes = models.IntegerField()