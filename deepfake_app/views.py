import os
from django.shortcuts import render, redirect, HttpResponse
from .forms import VideoUploadForm
from django.contrib.auth.models import User 
from .deepfakemodel import predict_deepfake  # Import your function
from django.contrib.auth import login
from django.contrib import messages
from django.contrib.auth import authenticate,login as auth_login, logout as auth_logout
from .user import UserRegisterForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from .forms import FeedbackForm
from .models import Feedback

@login_required(login_url='login')
def index(request):
    return render(request, 'index.html')


def login(request):
    if request.method=='POST':
        username=request.POST.get('username')
        pass1=request.POST.get('password')
        user=authenticate(request,username=username,password=pass1)
        
        if user is not None:
            auth_login(request,user)
            return redirect('upload')
        else:
            return HttpResponse("invalid Username or Passcode")

    return render(request, 'login.html')

def register(request):
    if request.method=='POST':
       uname=request.POST.get('username')
       email=request.POST.get('email')
       pass1=request.POST.get('password')

       my_user=User.objects.create_user(uname,email,pass1)
       my_user.save()
       return redirect('login')
    
    return render(request,'register.html')

def logout(request):
    auth_logout(request)
    return redirect('login')

@login_required(login_url='login')
def result(request):
    if request.method == 'POST':
        feedback_text = request.POST['feedback']
        print(feedback_text)
        if feedback_text:
            # Save feedback to the database
            # Feedback.objects.create(user=request.user, feedback_text=feedback_text)
            obj = Feedback(user= request.user, feedback_text=feedback_text)
            obj.save()
        # After saving feedback, redirect to the upload page
        return redirect('upload')



@login_required(login_url='login')
def upload_video(request):
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = request.FILES['video']
            
            # Define the directory where the file will be saved
            upload_dir = os.path.join('media', 'uploads')
            
            # Ensure the directory exists
            if not os.path.exists(upload_dir):
                os.makedirs(upload_dir)
            
            # Define the full path for the video
            video_path = os.path.join(upload_dir, video.name)
            
            # Save the video temporarily
            with open(video_path, 'wb+') as destination:
                for chunk in video.chunks():
                    destination.write(chunk)

            # Call the prediction function with the video path as an argument
            is_deepfake = predict_deepfake(video_path)  # Pass video_path to the function

            # Optionally delete the file after processing
            os.remove(video_path)

            # Return the result to the template
            return render(request, 'result.html', {'is_deepfake': is_deepfake})
    else:
        form = VideoUploadForm()

    return render(request, 'upload.html', {'form': form})
