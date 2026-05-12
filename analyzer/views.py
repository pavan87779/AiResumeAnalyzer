from django.shortcuts import (
    render,
    redirect,
    get_object_or_404
)

from django.contrib.auth.decorators import login_required

from django.contrib import messages

from django.http import JsonResponse

from django.core.paginator import Paginator

from collections import Counter

import json

from .forms import (
    ResumeUploadForm,
    JobDescriptionForm
)

from .models import Resume

from .utils import (
    extract_resume_text,
    extract_skills,
    calculate_ats_score,
    calculate_job_match
)


# HOME PAGE

def home(request):

    if request.user.is_authenticated:

        resumes = Resume.objects.filter(
            user=request.user
        )

        total_resumes = resumes.count()

        average_ats = 0

        if total_resumes > 0:

            average_ats = int(

                sum(
                    resume.ats_score or 0
                    for resume in resumes
                ) / total_resumes

            )

    else:

        total_resumes = 0

        average_ats = 0

    context = {

        'total_resumes': total_resumes,

        'average_ats': average_ats,

    }

    return render(
        request,
        'home.html',
        context
    )


# UPLOAD RESUME

@login_required
def upload_resume(request):

    if request.method == 'POST':

        form = ResumeUploadForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            resume = form.save(commit=False)

            resume.user = request.user

            resume.save()

            extracted_text = extract_resume_text(
                resume.resume_file.path
            )

            detected_skills = extract_skills(
                extracted_text
            )

            ats_score, suggestions = calculate_ats_score(
                extracted_text,
                detected_skills
            )

            resume.extracted_text = extracted_text

            resume.skills = ", ".join(
                detected_skills
            )

            resume.ats_score = ats_score

            resume.suggestions = "\n".join(
                suggestions
            )

            resume.save()

            messages.success(
                request,
                "Resume analyzed successfully!"
            )

            return redirect('resume_list')

    else:

        form = ResumeUploadForm()

    return render(
        request,
        'upload_resume.html',
        {'form': form}
    )


# RESUME LIST

@login_required
def resume_list(request):

    resumes = Resume.objects.filter(
        user=request.user
    )

    # SEARCH

    search_query = request.GET.get('search')

    if search_query:

        resumes = resumes.filter(
            title__icontains=search_query
        )

    # ATS FILTER

    min_score = request.GET.get('min_score')

    if min_score:

        resumes = resumes.filter(
            ats_score__gte=min_score
        )

    # SORTING

    sort_by = request.GET.get('sort')

    if sort_by == 'oldest':

        resumes = resumes.order_by(
            'uploaded_at'
        )

    else:

        resumes = resumes.order_by(
            '-uploaded_at'
        )

    # PAGINATION

    paginator = Paginator(resumes, 4)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    context = {

        'page_obj': page_obj,

    }

    return render(
        request,
        'resume_list.html',
        context
    )


# JOB MATCHING

@login_required
def job_match(request, resume_id):

    resume = get_object_or_404(

        Resume,

        id=resume_id,

        user=request.user

    )

    if request.method == 'POST':

        form = JobDescriptionForm(
            request.POST
        )

        if form.is_valid():

            job_description = form.cleaned_data[
                'job_description'
            ]

            match_score, missing_skills = calculate_job_match(
                resume.extracted_text,
                job_description
            )

            resume.job_description = job_description

            resume.match_score = match_score

            resume.missing_skills = ", ".join(
                missing_skills
            )

            resume.save()

            messages.success(
                request,
                "Job matching completed!"
            )

            return redirect('resume_list')

    else:

        form = JobDescriptionForm()

    return render(
        request,
        'job_match.html',
        {
            'form': form,
            'resume': resume
        }
    )


# ANALYTICS DASHBOARD

@login_required
def analytics_dashboard(request):

    resumes = Resume.objects.filter(
        user=request.user
    )

    total_resumes = resumes.count()

    average_ats = 0

    if total_resumes > 0:

        average_ats = int(

            sum(
                resume.ats_score or 0
                for resume in resumes
            ) / total_resumes

        )

    all_skills = []

    for resume in resumes:

        if resume.skills:

            skills_list = resume.skills.split(',')

            cleaned_skills = [

                skill.strip()

                for skill in skills_list

                if skill.strip()

            ]

            all_skills.extend(cleaned_skills)

    top_skills = Counter(all_skills).most_common(5)

    skill_labels = [
        skill[0]
        for skill in top_skills
    ]

    skill_counts = [
        skill[1]
        for skill in top_skills
    ]

    ats_scores = [
        resume.ats_score
        for resume in resumes
    ]

    resume_titles = [
        resume.title
        for resume in resumes
    ]

    context = {

        'total_resumes': total_resumes,

        'average_ats': average_ats,

        'skill_labels': json.dumps(skill_labels),

        'skill_counts': json.dumps(skill_counts),

        'ats_scores': json.dumps(ats_scores),

        'resume_titles': json.dumps(resume_titles),

    }

    return render(
        request,
        'analytics_dashboard.html',
        context
    )


# ALL RESUMES API

@login_required
def resumes_api(request):

    resumes = Resume.objects.filter(
        user=request.user
    )

    data = []

    for resume in resumes:

        data.append({

            'id': resume.id,

            'title': resume.title,

            'skills': resume.skills,

            'ats_score': resume.ats_score,

            'match_score': resume.match_score,

            'uploaded_at': resume.uploaded_at.strftime(
                "%Y-%m-%d %H:%M"
            ),

        })

    return JsonResponse({

        'status': 'success',

        'count': len(data),

        'resumes': data

    })


# SINGLE RESUME API

@login_required
def single_resume_api(request, resume_id):

    resume = get_object_or_404(

        Resume,

        id=resume_id,

        user=request.user

    )

    data = {

        'id': resume.id,

        'title': resume.title,

        'skills': resume.skills,

        'ats_score': resume.ats_score,

        'match_score': resume.match_score,

        'missing_skills': resume.missing_skills,

        'suggestions': resume.suggestions,

        'uploaded_at': resume.uploaded_at.strftime(
            "%Y-%m-%d %H:%M"
        ),

    }

    return JsonResponse(data)


# ANALYTICS API

@login_required
def analytics_api(request):

    resumes = Resume.objects.filter(
        user=request.user
    )

    total_resumes = resumes.count()

    average_ats = 0

    if total_resumes > 0:

        average_ats = int(

            sum(
                resume.ats_score or 0
                for resume in resumes
            ) / total_resumes

        )

    all_skills = []

    for resume in resumes:

        if resume.skills:

            skills = resume.skills.split(',')

            all_skills.extend(skills)

    top_skills = Counter(all_skills).most_common(5)

    data = {

        'total_resumes': total_resumes,

        'average_ats_score': average_ats,

        'top_skills': top_skills,

    }

    return JsonResponse(data)


# EDIT RESUME

@login_required
def edit_resume(request, resume_id):

    resume = get_object_or_404(

        Resume,

        id=resume_id,

        user=request.user

    )

    if request.method == 'POST':

        form = ResumeUploadForm(

            request.POST,

            request.FILES,

            instance=resume

        )

        if form.is_valid():

            updated_resume = form.save(
                commit=False
            )

            if request.FILES.get(
                'resume_file'
            ):

                extracted_text = extract_resume_text(
                    updated_resume.resume_file.path
                )

                detected_skills = extract_skills(
                    extracted_text
                )

                ats_score, suggestions = calculate_ats_score(
                    extracted_text,
                    detected_skills
                )

                updated_resume.extracted_text = extracted_text

                updated_resume.skills = ", ".join(
                    detected_skills
                )

                updated_resume.ats_score = ats_score

                updated_resume.suggestions = "\n".join(
                    suggestions
                )

            updated_resume.save()

            messages.success(
                request,
                "Resume updated successfully!"
            )

            return redirect('resume_list')

    else:

        form = ResumeUploadForm(
            instance=resume
        )

    return render(
        request,
        'edit_resume.html',
        {
            'form': form,
            'resume': resume
        }
    )


# DELETE RESUME

@login_required
def delete_resume(request, resume_id):

    resume = get_object_or_404(

        Resume,

        id=resume_id,

        user=request.user

    )

    if request.method == 'POST':

        resume.delete()

        messages.success(
            request,
            "Resume deleted successfully!"
        )

        return redirect('resume_list')

    return render(
        request,
        'delete_resume.html',
        {'resume': resume}
    )


# REANALYZE RESUME

@login_required
def reanalyze_resume(request, resume_id):

    resume = get_object_or_404(

        Resume,

        id=resume_id,

        user=request.user

    )

    extracted_text = extract_resume_text(
        resume.resume_file.path
    )

    detected_skills = extract_skills(
        extracted_text
    )

    ats_score, suggestions = calculate_ats_score(
        extracted_text,
        detected_skills
    )

    resume.extracted_text = extracted_text

    resume.skills = ", ".join(
        detected_skills
    )

    resume.ats_score = ats_score

    resume.suggestions = "\n".join(
        suggestions
    )

    resume.save()

    messages.success(
        request,
        "Resume re-analyzed successfully!"
    )

    return redirect('resume_list')