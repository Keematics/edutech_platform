"""
Utility functions for course management
"""
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.mail import EmailMessage
from django.template.loader import render_to_string
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph
from datetime import datetime
from .models import Certificate


def generate_certificate(enrollment):
    """
    Generate a PDF certificate for completed certification
    """
    # Create certificate record
    certificate = Certificate.objects.create(enrollment=enrollment)
    
    # Create PDF
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=landscape(letter))
    width, height = landscape(letter)
    
    # Set colors matching the theme
    primary_color = colors.HexColor('#605C4E')
    accent_color = colors.HexColor('#A49966')
    light_color = colors.HexColor('#EAFFDA')
    
    # Draw border
    p.setStrokeColor(accent_color)
    p.setLineWidth(3)
    p.rect(0.5*inch, 0.5*inch, width-inch, height-inch)
    
    p.setStrokeColor(primary_color)
    p.setLineWidth(1)
    p.rect(0.6*inch, 0.6*inch, width-1.2*inch, height-1.2*inch)
    
    # Add decorative elements
    p.setFillColor(light_color)
    p.setStrokeColor(accent_color)
    p.circle(width/2, height-1.5*inch, 0.3*inch, fill=1)
    
    # Title
    p.setFont("Helvetica-Bold", 40)
    p.setFillColor(primary_color)
    p.drawCentredString(width/2, height-2*inch, "Certificate of Completion")
    
    # Subtitle
    p.setFont("Helvetica", 18)
    p.setFillColor(accent_color)
    p.drawCentredString(width/2, height-2.5*inch, "This is to certify that")
    
    # Learner name
    p.setFont("Helvetica-Bold", 32)
    p.setFillColor(primary_color)
    learner_name = f"{enrollment.learner.first_name} {enrollment.learner.last_name}"
    if not learner_name.strip():
        learner_name = enrollment.learner.username
    p.drawCentredString(width/2, height-3.2*inch, learner_name)
    
    # Completion text
    p.setFont("Helvetica", 16)
    p.setFillColor(colors.black)
    p.drawCentredString(width/2, height-3.8*inch, "has successfully completed the professional certification")
    
    # Certification name
    p.setFont("Helvetica-Bold", 24)
    p.setFillColor(accent_color)
    
    # Handle long certification names
    cert_name = enrollment.certification.title
    if len(cert_name) > 50:
        # Split into two lines
        words = cert_name.split()
        mid = len(words) // 2
        line1 = ' '.join(words[:mid])
        line2 = ' '.join(words[mid:])
        p.drawCentredString(width/2, height-4.5*inch, line1)
        p.drawCentredString(width/2, height-4.9*inch, line2)
        y_position = height-5.5*inch
    else:
        p.drawCentredString(width/2, height-4.7*inch, cert_name)
        y_position = height-5.3*inch
    
    # Date and certificate number
    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)
    issue_date = certificate.issued_at.strftime("%B %d, %Y")
    p.drawCentredString(width/2, y_position, f"Issued on {issue_date}")
    
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/2, y_position-0.3*inch, f"Certificate Number: {certificate.certificate_number}")
    
    # Footer - Platform name
    p.setFont("Helvetica-Bold", 14)
    p.setFillColor(primary_color)
    p.drawCentredString(width/2, 1.2*inch, "EduTech Learning Platform")
    
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/2, 0.9*inch, "Computer Networking and Hardware Maintenance")
    
    # Signature line (optional - tutor signature)
    p.setStrokeColor(primary_color)
    p.line(width/2 - 1.5*inch, 2*inch, width/2 + 1.5*inch, 2*inch)
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.black)
    tutor_name = f"{enrollment.certification.tutor.first_name} {enrollment.certification.tutor.last_name}"
    if not tutor_name.strip():
        tutor_name = enrollment.certification.tutor.username
    p.drawCentredString(width/2, 1.7*inch, tutor_name)
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/2, 1.5*inch, "Course Instructor")
    
    p.showPage()
    p.save()
    
    # Save PDF to certificate
    pdf = buffer.getvalue()
    buffer.close()
    
    filename = f"certificate_{certificate.certificate_number}.pdf"
    certificate.certificate_file.save(filename, ContentFile(pdf), save=True)
    
    return certificate


def send_certificate_email(enrollment, certificate):
    """
    Send certificate to learner's email
    """
    subject = f'Congratulations! Your {enrollment.certification.title} Certificate'
    
    context = {
        'learner_name': f"{enrollment.learner.first_name} {enrollment.learner.last_name}" or enrollment.learner.username,
        'certification_title': enrollment.certification.title,
        'certificate_number': certificate.certificate_number,
        'issue_date': certificate.issued_at.strftime("%B %d, %Y"),
    }
    
    message = render_to_string('courses/emails/certificate_email.html', context)
    
    email = EmailMessage(
        subject=subject,
        body=message,
        to=[enrollment.learner.email]
    )
    
    email.content_subtype = 'html'
    
    # Attach certificate PDF
    if certificate.certificate_file:
        email.attach_file(certificate.certificate_file.path)
    
    try:
        email.send()
        return True
    except Exception as e:
        print(f"Error sending certificate email: {e}")
        return False