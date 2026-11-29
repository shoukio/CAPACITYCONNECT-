from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.colors import HexColor
from io import BytesIO
from .models import Certificate


@login_required
def certificate_list(request):
    certificates = Certificate.objects.filter(employee=request.user)
    return render(request, 'certificates/list.html', {'certificates': certificates})


@login_required
def certificate_pdf(request, pk):
    certificate = get_object_or_404(Certificate, pk=pk, employee=request.user)
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)
    pdf.setFillColor(HexColor('#111827'))
    pdf.rect(0, 0, width, height, fill=1)
    pdf.setFillColor(HexColor('#635BFF'))
    pdf.setFont('Helvetica-Bold', 18)
    pdf.drawCentredString(width/2, height-80, 'CAPACITY CONNECT')
    pdf.setFillColor(HexColor('#FFFFFF'))
    pdf.setFont('Helvetica-Bold', 34)
    pdf.drawCentredString(width/2, height-170, 'Certificate of Completion')
    pdf.setFont('Helvetica', 16)
    pdf.drawCentredString(width/2, height-220, 'This certifies that')
    pdf.setFont('Helvetica-Bold', 28)
    pdf.drawCentredString(width/2, height-270, certificate.employee.full_name or certificate.employee.username)
    pdf.setFont('Helvetica', 16)
    pdf.drawCentredString(width/2, height-320, f'has successfully completed {certificate.course.title}')
    pdf.setFont('Helvetica', 12)
    pdf.drawCentredString(width/2, 110, f'Certificate ID: {certificate.certificate_id}')
    pdf.drawCentredString(width/2, 75, f'Authorized by {certificate.authorized_name}')
    pdf.save()
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="certificate-{certificate.certificate_id}.pdf"'
    return response
