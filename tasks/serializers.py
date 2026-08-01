from rest_framework import serializers

from .models import Task

class TaskCreateSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Task
        fields = ('title', 'description')

class TaskListSerializer(serializers.ModelSerializer):
    total_time_minutes = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'total_time_minutes']

class TaskDetailSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="user.username", read_only=True)
    
    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'status', 'owner')

class AssignTaskSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()
    user_id = serializers.IntegerField()

class CompleteOrRemoveTaskSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()


class CommentSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()
    text = serializers.CharField()

class StartTimerSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()


class StopTimerSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()

class AddTimeLogSerializer(serializers.Serializer):
    task_id = serializers.IntegerField()
    date = serializers.DateField()
    duration_minutes = serializers.IntegerField(min_value=1)
