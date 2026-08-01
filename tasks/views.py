
from rest_framework.generics import GenericAPIView
from tasks.serializers import TaskListSerializer, TaskCreateSerializer, TaskDetailSerializer, AssignTaskSerializer, CompleteOrRemoveTaskSerializer, CommentSerializer, StartTimerSerializer, StopTimerSerializer, AddTimeLogSerializer
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from django.core.mail import send_mail
from tasks.models import Task
from django.contrib.auth.models import User
from django.db.models import Sum, Value
from django.db.models.functions import Coalesce
from dateutil.relativedelta import relativedelta
from django.utils import timezone
from django.db.models import Q

# Create your views here.
class CreateTaskView(GenericAPIView):
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.create_task(request)

    def create_task(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=201)

class TaskListView(GenericAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return self.get_tasks(request)
    
    def get_tasks(self, request):
        tasks = Task.objects.filter(user=request.user).annotate(total_time_minutes=Coalesce(Sum("time_logs__duration_minutes"), Value(0)))
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data, status=200)

class TaskDetailView(GenericAPIView):
    serializer_class = TaskDetailSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request, task_id):
        return self.get_task(request, task_id)
    
    def get_task(self, request, task_id):
        task = get_object_or_404(
            Task,
            id=task_id,
            user=request.user
        )
        serializer = self.get_serializer(task)
        return Response(serializer.data)

class TaskFilterView(GenericAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return self.get_filtered_tasks_by_user_id(request)
    
    def get_filtered_tasks_by_user_id(self, request):
        user_id = request.query_params.get('user_id')
        tasks = Task.objects.filter(user_id=user_id)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data, status=200)
    
    def get(self, request):
        return self.get_filtered_tasks_by_status(request)
    
    def get_filtered_tasks_by_status(self, request):
        status = request.query_params.get('status')
        tasks = Task.objects.filter(status=status)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data, status=200)

class AssignTaskView(GenericAPIView):
    serializer_class = AssignTaskSerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        return self.assign_task(request)

    def assign_task(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']
        user_id = serializer.validated_data['user_id']

        task = get_object_or_404(Task, id=task_id)
        user = get_object_or_404(User, id=user_id)

        task.user = user
        task.save()

        send_mail(subject="Assigned task", message=f"The task {task.title} has been assigned to you", from_email="example@example.com", recipient_list=[user.email])
        return Response({"detail": "Task assigned successfully"},status=200)

class CompleteTaskView(GenericAPIView):
    serializer_class = CompleteOrRemoveTaskSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.complete_task(request)

    def complete_task(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']

        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.status = Task.Status.COMPLETED
        task.save()
        send_mail(subject="Task completed", message=f"The task {task.title} has been completed", from_email="example@example.com", recipient_list=[task.user.email])
        return Response({"detail": "Task completed successfully"}, status=200)

class RemoveTaskView(GenericAPIView):
    serializer_class = CompleteOrRemoveTaskSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.remove_task(request)

    def remove_task(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']

        task = get_object_or_404(Task, id=task_id, user=request.user)
        task.delete()
        return Response({"detail": "Task removed successfully"}, status=200)

class AddCommentView(GenericAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.add_comment(request)

    def add_comment(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']
        text = serializer.validated_data['text']

        task = get_object_or_404(Task, id=task_id, user=request.user)
        comment = Comment.objects.create(task=task, comment=text, user=request.user)

        send_mail(subject="New comment", message=f"A new comment has been added to task {task.title}: {comment.comment}", from_email="example@example.com", recipient_list=[request.user.email])
        return Response({"id": comment.id}, status=201)

class ViewTaskCommentsView(GenericAPIView):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request, task_id):
        return self.view_task_comments(request, task_id)

    def view_task_comments(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        comments = task.comments.all()
        serializer = self.get_serializer(comments, many=True)
        return Response(serializer.data, status=200)

class TaskSearchView(GenericAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return self.search_tasks(request)

    def search_tasks(self, request):
        search_term = request.query_params.get('search')
        if not search_term:
            return Response({"detail": "Search term is required"}, status=400)
        tasks = Task.objects.filter(user=request.user, title__icontains=search_term)
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data, status=200)



class StartTimerView(GenericAPIView):
    serializer_class = StartTimerSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.start_timer(request)

    def start_timer(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        task_id = serializer.validated_data['task_id']
        task = get_object_or_404(Task, id=task_id, user=request.user)
        timer = Timer.objects.create(task=task, user=request.user)
        return Response({"timer_id": timer.id, "start_time": timer.start_time}, status=201)

    
class StopTimerView(GenericAPIView):
    serializer_class = StopTimerSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self.stop_timer(request)

    def stop_timer(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']
        task = get_object_or_404(Task, id=task_id, user=request.user)
        timer = get_object_or_404(TaskTimer, task=task, user=request.user)
        end_time = timezone.now()
        duration = end_time - timer.start_time
        time_log = TimeLog.objects.create(task=task, user=request.user, date=end_time.date(), duration=duration)
        timer.delete()
        return Response({"message": "Timer stopped successfully", "duration": duration}, status=200)


class AddTimeLogView(GenericAPIView):
    serializer_class = AddTimeLogSerializer
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        return self.add_time_log(request)
    
    def add_time_log(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        task_id = serializer.validated_data['task_id']
        date = serializer.validated_data['date']
        duration_minutes = serializer.validated_data['duration_minutes']
        task = get_object_or_404(Task, id=task_id, user=request.user)
        time_log = TimeLog.objects.create(task=task, user=request.user, date=date, duration_minutes=duration_minutes)
        return Response({"message": "Time log added successfully"}, status=201)


class TaskTimeLogsView(GenericAPIView):
    serializer_class = TimeLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get(self, request, task_id):
        return self.get_time_logs(request, task_id)

    def get_time_logs(self, request, task_id):
        task = get_object_or_404(Task, id=task_id, user=request.user)
        time_logs = task.time_logs.all()
        serializer = self.get_serializer(time_logs, many=True)
        return Response(serializer.data, status=200)

class LoggedTimeLastMonthView(GenericAPIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return self.get_logged_time_last_month(request)
    
    def get_logged_time_last_month(self, request):
        today = timezone.now().date()
        first_day_current_month = today.replace(day=1)
        first_day_last_month = first_day_current_month - relativedelta(months=1)
        total_time = TimeLog.objects.filter(user=request.user, date__gte=first_day_last_month, date__lt=first_day_current_month).aggregate(total_minutes=Sum('duration_minutes'))
        return Response({"total_minutes": total_time['total_minutes'] or 0 }, status=200)

class TopTasksView(GenericAPIView):
    serializer_class = TaskListSerializer
    permission_classes = [IsAuthenticated]


    def get(self, request):
        return self.get_top_tasks(request)

    def get_top_tasks(self, request):
        today = timezone.now().date()
        first_day_current_month = today.replace(day=1)
        first_day_last_month = first_day_current_month - relativedelta(months=1)
        tasks = Task.objects.filter(
    user=request.user
).annotate(
    total_time_minutes=Coalesce(
        Sum(
            "time_logs__duration_minutes",
            filter=Q(
                time_logs__date__gte=first_day_last_month,
                time_logs__date__lt=first_day_current_month
            )
        ),
        Value(0)
    )
).order_by(
    "-total_time_minutes"
)[:20]
        serializer = self.get_serializer(tasks, many=True)
        return Response(serializer.data, status=200)