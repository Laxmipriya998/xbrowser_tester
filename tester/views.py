import os
import threading
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.urls import reverse
from .forms import TestRequestForm
from .models import TestRun, TestResult
from .selenium_runner.runner import SeleniumRunner

def index(request):
    if request.method == 'POST':
        form = TestRequestForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            browsers = form.cleaned_data['browsers']
            # create TestRun record
            run = TestRun.objects.create(url=url, browsers=','.join(browsers), status='pending')
            # synchronous run (but tests inside are parallel per browser)
            run.status = 'running'
            run.save()
            try:
                runner = SeleniumRunner(url=url, run_obj=run, browsers=browsers)
                runner.run_all()  # this will run tests and save results
                run.status = 'done'
                run.save()
            except Exception as e:
                run.status = 'failed'
                run.notes = str(e)
                run.save()
            return redirect(reverse('tester:view_run', args=[run.id]))
    else:
        form = TestRequestForm()
    recent_runs = TestRun.objects.all().order_by('-created_at')[:10]
    return render(request, 'tester/index.html', {'form': form, 'recent_runs': recent_runs})

def view_run(request, run_id):
    run = get_object_or_404(TestRun, id=run_id)
    results = run.results.all()
    return render(request, 'tester/results.html', {'run': run, 'results': results})
