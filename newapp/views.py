from django.shortcuts import redirect, reverse, HttpResponse,render,get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import EmployeeData,Jobs
from .forms import EmployeeForm,JobForm
from django.core.exceptions import ValidationError
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.contrib.auth import logout
from django.views.decorators.http import require_POST
from django.db.models.deletion import ProtectedError

@login_required
def Employee_list(request):
    records=EmployeeData.objects.all()
    mydict={'records':records}
    return render(request,'Listingpage.html',context=mydict)



@login_required
def AddEmployee(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('employee_list')  # Replace with your URL name for employee list view
    else:
        form = EmployeeForm()
    
    return render(request, 'Add.html', {'form': form})



@login_required
def EditEmployee(request,id=None):
    one_rec=get_object_or_404(EmployeeData, pk=id)
    form=EmployeeForm(request.POST or None,request.FILES or None, instance=one_rec)
    if form.is_valid():
        form.save()
        return redirect('/')
    mydict= {'form':form}
    return render(request,'Edit.html',context=mydict)



@login_required
def DeleteEmployee(request, eid):
    employee = get_object_or_404(EmployeeData, pk=eid)

    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')  # Redirect to the employee list view after deletion

    context = {
        'employee': employee,
    }
    return render(request, 'Delete.html', context)


@login_required
def ViewEmployee(request,eid=None):
    mydict={}
    one_rec = get_object_or_404(EmployeeData, pk=eid)
    mydict['employee']=one_rec
    return render(request,'View.html',mydict)





@login_required
def job_list(request):
    jobs = Jobs.objects.all()
    context = {'jobs': jobs}
    return render(request, 'Listingpage_jobs.html', context)


@login_required
def add_job(request):
    if request.method == 'POST':
        form = JobForm(request.POST)
        if form.is_valid():
            # Swap descar and descen fields
            form.save()
            return redirect('job_list')
    else:
        form = JobForm()
    
    return render(request, 'Add_jobs.html', {'form': form})

@login_required
def edit_job(request, id):
    job = get_object_or_404(Jobs, id=id)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect('job_list')  # Redirect to job list view
    else:
        form = JobForm(instance=job)

    return render(request, 'Edit_jobs.html', {'form': form})



@login_required
def delete_job(request, id):
    job = get_object_or_404(Jobs, id=id)
    if request.method == 'POST':
        try:
            job.delete()
            messages.success(request, 'Job deleted successfully.')
        except (ValidationError, ProtectedError) as e:
            messages.error(request, str(e))
        return redirect('job_list')

    context = {'job': job}
    return render(request, 'Delete_jobs.html', context)

@login_required
def view_job(request, id):
    job = get_object_or_404(Jobs, id=id)
    context = {'job': job}
    return render(request, 'View_jobs.html', context)



@login_required
def get_announcements(request):
    return render(request, 'announcements.html', {'announcements': [{'title': 'Portfolio demonstration', 'body': 'Synthetic announcement. No corporate services are contacted.'}]})

@require_POST
def sign_out(request):
    logout(request)
    return redirect('signed_out')

def signed_out(request):
    return render(request, 'signed_out.html')
