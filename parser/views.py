import csv
import json
import io
from django.http import JsonResponse, HttpResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import ParsedResume
from .ai_service import parse_resume_with_ai


def index(request):
    """Serve the main UI page."""
    return render(request, 'parser/index.html')


@csrf_exempt
@require_http_methods(["POST"])
def parse_resume_view(request):
    """
    Parse raw resume text or file and store in database.
    Accepts multipart/form-data with 'input_text' and/or 'file' fields.
    Returns parsed and normalized JSON.
    """
    try:
        # Check if JSON or form data
        if request.content_type == 'application/json':
            body = json.loads(request.body)
            input_text = body.get('input_text', '').strip()
            file_obj = None
        else:
            input_text = request.POST.get('input_text', '').strip()
            file_obj = request.FILES.get('file')

        if not input_text and not file_obj:
            return JsonResponse({
                'error': 'No input text or file provided'
            }, status=400)

        # Parse the resume using the AI service
        parsed_data = parse_resume_with_ai(input_text, file_obj)

        # Check for AI errors
        ai_error = parsed_data.pop('_error', None)

        # Store in database
        resume = ParsedResume.objects.create(
            name=parsed_data.get('name'),
            education=parsed_data.get('education'),
            location=parsed_data.get('location'),
            skills=parsed_data.get('skills', []),
            experience_years=parsed_data['experience']['years'],
            experience_level=parsed_data['experience']['experience_level'],
            raw_input=file_obj.name if file_obj else input_text,
        )

        response_data = {
            'success': True,
            'data': resume.to_dict(),
        }
        if ai_error:
            response_data['warning'] = ai_error

        return JsonResponse(response_data)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON body'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def get_resumes(request):
    """Return all parsed resumes as JSON."""
    resumes = ParsedResume.objects.all()
    data = [r.to_dict() for r in resumes]
    return JsonResponse({'resumes': data})


@require_http_methods(["GET"])
def export_csv(request):
    """Export all parsed resumes as CSV."""
    resumes = ParsedResume.objects.all()

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['ID', 'Name', 'Education', 'Location', 'Skills', 'Experience Years', 'Experience Level', 'Created At'])

    for r in resumes:
        writer.writerow([
            r.pk,
            r.name or '',
            r.education or '',
            r.location or '',
            ', '.join(r.skills) if r.skills else '',
            r.experience_years,
            r.experience_level,
            r.created_at.strftime('%Y-%m-%d %H:%M:%S') if r.created_at else '',
        ])

    response = HttpResponse(buffer.getvalue(), content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="resumes.csv"'
    return response


@require_http_methods(["GET"])
def export_json(request):
    """Export all parsed resumes as JSON file."""
    resumes = ParsedResume.objects.all()
    data = [r.to_dict() for r in resumes]
    response = HttpResponse(
        json.dumps(data, indent=2),
        content_type='application/json'
    )
    response['Content-Disposition'] = 'attachment; filename="resumes.json"'
    return response


@csrf_exempt
@require_http_methods(["DELETE"])
def delete_resume(request, resume_id):
    """Delete a specific resume entry."""
    try:
        resume = ParsedResume.objects.get(pk=resume_id)
        resume.delete()
        return JsonResponse({'success': True, 'message': f'Resume #{resume_id} deleted'})
    except ParsedResume.DoesNotExist:
        return JsonResponse({'error': 'Resume not found'}, status=404)


@csrf_exempt
@require_http_methods(["DELETE"])
def clear_all(request):
    """Delete all resume entries."""
    count = ParsedResume.objects.count()
    ParsedResume.objects.all().delete()
    return JsonResponse({'success': True, 'message': f'{count} resumes deleted'})
