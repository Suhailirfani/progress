from django.shortcuts import render
from django.urls import reverse

# Create your views here.
def home_page(request):
    return render(request, 'home_page.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import Stream, Student, Teacher, Subject

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Student, Teacher

CustomUser = get_user_model()

@login_required
def create_user(request):
    classroom = ClassRoom.objects.all()
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        role = request.POST.get("role")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        # ✅ Basic checks
        if password1 != password2:
            messages.error(request, "Passwords don’t match ❌")
            return redirect("create_user")

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, "Username already exists ❌")
            return redirect("create_user")

        # ✅ Create user
        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            first_name=first_name,
            last_name=last_name,
            role=role,
            password=password1,
        )

        # ✅ Handle role-specific details
        if role == "student":
            roll_no = request.POST.get("roll_no")
            classroom_id = request.POST.get("classroom")
            Student.objects.create(user=user, roll_no=roll_no, classroom_id=classroom_id)

        elif role == "teacher":
            Teacher.objects.create(user=user)

        messages.success(request, f"User {username} created successfully ✅")
        return redirect("create_user")

    return render(request, "admins/create_user.html", {
        'classroom':classroom
        })

import pandas as pd
from django.shortcuts import render, redirect,get_object_or_404
from django.contrib import messages
from .forms import UserUploadForm
from .models import CustomUser, Student, Teacher, ClassRoom

def upload_users(request):
    if request.method == "POST":
        form = UserUploadForm(request.POST, request.FILES)
        if form.is_valid():
            file = request.FILES["file"]

            # Read Excel/CSV with pandas
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            else:
                df = pd.read_excel(file)

            created_count = 0
            for _, row in df.iterrows():
                if not CustomUser.objects.filter(username=row['username']).exists():
                    user = CustomUser.objects.create_user(
                        username=row['username'],
                        email=row['email'],
                        password=row['password'],
                        first_name=row['first_name'],
                        last_name=row['last_name'],
                        role=row['role']
                    )

                    # If student → attach classroom
                    if row['role'] == 'student':
                        stream, _ = Stream.objects.get_or_create(name=row['stream'])
                        classroom, _ = ClassRoom.objects.get_or_create(
                            name=row['classroom'],
                            stream=stream
                        )
                        Student.objects.create(
                            user=user,
                            roll_no=row['roll_no'],
                            classroom=classroom,
                        )

                    # If teacher
                    elif row['role'] == 'teacher':
                        Teacher.objects.create(user=user)

                    created_count += 1

            messages.success(request, f"{created_count} users created successfully!")
            return redirect("upload_users")
    else:
        form = UserUploadForm()

    return render(request, "admins/upload_users.html", {"form": form})

@login_required
def delete_user(request, user_id):
    from django.contrib import messages

    try:
        user = get_object_or_404(CustomUser, id=user_id)

        # prevent self-delete for safety
        if user == request.user:
            messages.error(request, "⚠️ You cannot delete your own account.")
            return redirect("user_list")

        username = user.username
        user.delete()
        messages.success(request, f"🗑️ User '{username}' deleted successfully.")
    except Exception as e:
        messages.error(request, f"❌ Error deleting user: {e}")

    return redirect("user_list")

@login_required
def user_list(request):
    users = CustomUser.objects.all()
    return render(request, "admins/user_list.html", {"users": users})

@login_required
def bulk_delete_users(request):
    from django.contrib import messages

    if request.method == "POST":
        user_ids = request.POST.getlist("user_ids")  # ✅ grab list of checked IDs
        if not user_ids:
            messages.warning(request, "⚠️ No users selected for deletion.")
            return redirect("user_list")

        # avoid self-delete
        if str(request.user.id) in user_ids:
            user_ids.remove(str(request.user.id))
            messages.error(request, "⚠️ You cannot delete your own account.")

        deleted_count = CustomUser.objects.filter(id__in=user_ids).delete()[0]
        messages.success(request, f"🗑️ {deleted_count} user(s) deleted successfully.")

    return redirect("user_list")

@login_required
def edit_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        role = request.POST.get("role")

        # ✅ basic checks
        if CustomUser.objects.exclude(id=user.id).filter(username=username).exists():
            messages.error(request, "Username already taken ❌")
            return redirect("edit_user", user_id=user.id)

        # ✅ update user fields
        user.username = username
        user.email = email
        user.first_name = first_name
        user.last_name = last_name
        user.role = role
        user.save()

        # ✅ role-specific updates
        if role == "student":
            roll_no = request.POST.get("roll_no")
            classroom_id = request.POST.get("classroom")
            classroom = get_object_or_404(ClassRoom, id=classroom_id)
            Student.objects.update_or_create(
                user=user,
                defaults={"roll_no": roll_no, "classroom": classroom},
            )
        elif role == "teacher":
            Teacher.objects.get_or_create(user=user)
        else:
            # if role is changed from student/teacher → admin etc
            Student.objects.filter(user=user).delete()
            Teacher.objects.filter(user=user).delete()

        messages.success(request, f"✅ User {username} updated successfully.")
        return redirect("user_list")

    classrooms = ClassRoom.objects.all()
    return render(request, "admins/edit_user.html", {
        "user_obj": user,
        "classrooms": classrooms,
    })


from django.contrib.auth import authenticate, login, logout

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)

            # Redirect by role
            if user.role == "admin":
                return redirect("dashboard")  # Admin dashboard
            elif user.role == "teacher":
                return redirect("dashboard")  # Teacher dashboard
            elif user.role == "student":
                return redirect("dashboard")  # Student dashboard
            else:
                return redirect("dashboard")

        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "admins/login.html")
from django.contrib.auth.decorators import login_required

@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


from .models import Student, Teacher, Mark

@login_required
def create_stream(request):
    if request.method == "POST":
        name = request.POST.get("name")
        if not name:
            messages.error(request, "Stream name is required ❌")
        elif Stream.objects.filter(name__iexact=name).exists():
            messages.error(request, f"Stream '{name}' already exists ❌")
        else:
            Stream.objects.create(name=name)
            messages.success(request, f"Stream '{name}' created ✅")
            return redirect("create_stream")

    streams = Stream.objects.all()
    return render(request, "admins/create_stream.html", {"streams": streams})

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import ClassRoom, Stream

@login_required
def create_classroom(request):
    classes=ClassRoom.objects.all()
    if request.method == "POST":
        name = request.POST.get("name")
        stream_id = request.POST.get("stream")

        try:
            stream = Stream.objects.get(id=stream_id)
            ClassRoom.objects.create(name=name, stream=stream)
            messages.success(request, f"Classroom {name} added ✅")
            return redirect("create_classroom")
        except Stream.DoesNotExist:
            messages.error(request, "Invalid stream ❌")

    streams = Stream.objects.all()
    return render(request, "admins/create_classroom.html", {"streams": streams, "classes":classes})


@login_required
def dashboard(request):
    students=Student.objects.all()
    teachers = Teacher.objects.all()
    if request.user.role == "admin":
        context={
            'teachers':teachers,
            'students':students
        }
        return render(request, "dashboards/admin_dashboard.html", context)
    elif request.user.role == "teacher":
        teacher = Teacher.objects.get(user=request.user)
        return render(request, "dashboards/teacher_dashboard.html", {"teacher": teacher})
    elif request.user.role == "student":
        student = Student.objects.get(user=request.user)
        return render(request, "dashboards/student_dashboard.html", {"student": student})
    else:
        return render(request, "base.html")

@login_required
def progress_card(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    marks = Mark.objects.filter(student=student)
    total = sum([m.marks_obtained for m in marks])
    max_total = sum([m.max_marks for m in marks])
    percentage = (total / max_total * 100) if max_total > 0 else 0
    return render(request, "card/progress_card.html", {
        "student": student,
        "marks": marks,
        "total": total,
        "percentage": round(percentage, 2)
    })

@login_required
def add_subject(request):
    from django.contrib import messages

    classrooms = ClassRoom.objects.all()
    subjects = Subject.objects.all()

    if request.method == "POST":
        name = request.POST.get("name")
        classroom_id = request.POST.get("classroom")
        stream_id = request.POST.get("stream")

        if name and classroom_id :
            classroom = get_object_or_404(ClassRoom, id=classroom_id)
            Subject.objects.create(
                name=name,
                classroom=classroom,
            )
            messages.success(request, f"✅ Subject '{name}' added successfully.")
            return redirect("add_subject")  # or wherever you want

        else:
            messages.error(request, "⚠️ All fields are required.")

    return render(request, "admins/add_subject.html", {
        "classrooms": classrooms,
        'subjects':subjects
    })

@login_required
def add_mark(request):
    from django.contrib import messages

    students = Student.objects.select_related("user", "classroom").all()
    subjects = Subject.objects.select_related("classroom").all()

    if request.method == "POST":
        student_id = request.POST.get("student")
        subject_id = request.POST.get("subject")
        marks_obtained = request.POST.get("marks_obtained")
        max_marks = request.POST.get("max_marks") or 100
        exam_type = request.POST.get("exam_type") or "Final Exam"

        if student_id and subject_id and marks_obtained:
            student = get_object_or_404(Student, id=student_id)
            subject = get_object_or_404(Subject, id=subject_id)

            try:
                # unique_together safeguard
                mark, created = Mark.objects.update_or_create(
                    student=student,
                    subject=subject,
                    exam_type=exam_type,
                    defaults={
                        "marks_obtained": marks_obtained,
                        "max_marks": max_marks
                    }
                )
                if created:
                    messages.success(request, "✅ Marks added successfully.")
                else:
                    messages.info(request, "✏️ Marks updated for this exam type.")
                return redirect("add_mark")  # reload or redirect to list
            except Exception as e:
                messages.error(request, f"⚠️ Error: {e}")
        else:
            messages.error(request, "⚠️ All fields are required.")

    return render(request, "card/add_marks.html", {
        "students": students,
        "subjects": subjects,
    })

from .models import ExamType, Mark

def students_list(request):
    classrooms = ClassRoom.objects.prefetch_related("student_set", "subject_set").all()
    exam_types = ExamType.objects.all()

    # get selected exam type
    selected_exam_id = request.GET.get("exam_type")
    if selected_exam_id:
        selected_exam = ExamType.objects.get(id=selected_exam_id)
    else:
        selected_exam = exam_types.first()  # default to first exam type

    marks = Mark.objects.filter(exam_type=selected_exam)
    marks_dict = {(m.student_id, m.subject_id): m.marks_obtained for m in marks}

    # ✅ Add a new exam type
    if request.method == "POST" and "new_exam_type" in request.POST:
        new_name = request.POST.get("new_exam_type").strip()
        if new_name:
            exam, created = ExamType.objects.get_or_create(name=new_name)
            messages.success(request, f"✅ Exam '{new_name}' added!")
            return redirect(f"{reverse('students_list')}?exam_type={exam.id}")

    # ✅ Save marks
    if request.method == "POST" and "save_marks" in request.POST:
        for key, value in request.POST.items():
            if key.startswith("marks_") and value.strip() != "":
                _, stu_id, sub_id = key.split("_")
                stu_id, sub_id = int(stu_id), int(sub_id)
                marks_val = float(value)

                student = Student.objects.get(id=stu_id)
                subject = Subject.objects.get(id=sub_id)

                Mark.objects.update_or_create(
                    student=student,
                    subject=subject,
                    exam_type=selected_exam,
                    defaults={"marks_obtained": marks_val, "max_marks": 80},
                )

        messages.success(request, f"✅ Marks saved for {selected_exam.name}!")
        return redirect(f"{reverse('students_list')}?exam_type={selected_exam.id}")

    return render(
        request,
        "card/students_list.html",
        {
            "classrooms": classrooms,
            "exam_types": exam_types,
            "selected_exam": selected_exam,
            "marks_dict": marks_dict,
        },
    )
