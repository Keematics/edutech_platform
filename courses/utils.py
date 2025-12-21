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
import cloudinary.uploader


from .models import Certificate


def generate_certificate(enrollment):
    """
    Generate a PDF certificate for completed certification - CLOUDINARY VERSION
    """
    # Create PDF in memory first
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
    p.setFont("Helvetica-Bold", 22)  # Slightly smaller for better fit
    p.setFillColor(accent_color)
    
    # Handle long certification names
    cert_name = enrollment.certification.title
    if len(cert_name) > 60:
        # Split into two lines
        words = cert_name.split()
        mid = len(words) // 2
        line1 = ' '.join(words[:mid])
        line2 = ' '.join(words[mid:])
        p.drawCentredString(width/2, height-4.4*inch, line1)
        p.drawCentredString(width/2, height-4.8*inch, line2)
        y_position = height-5.3*inch
    else:
        p.drawCentredString(width/2, height-4.6*inch, cert_name)
        y_position = height-5.1*inch
    
    # Date and certificate number
    p.setFont("Helvetica", 12)
    p.setFillColor(colors.black)
    issue_date = datetime.now().strftime("%B %d, %Y")
    p.drawCentredString(width/2, y_position, f"Issued on {issue_date}")
    
    # Signature lines for both Learner and Authority
    signature_y = 1.8*inch
    
    # Left side - Learner Signature
    p.setStrokeColor(primary_color)
    p.line(width/4 - 1.2*inch, signature_y, width/4 + 1.2*inch, signature_y)
    
    # Check if learner has signature image
    if hasattr(enrollment.learner, 'learner_profile') and enrollment.learner.learner_profile.signature:
        try:
            from PIL import Image
            import urllib.request
            # Download signature from Cloudinary
            signature_url = enrollment.learner.learner_profile.signature.url
            img_temp = BytesIO(urllib.request.urlopen(signature_url).read())
            img = Image.open(img_temp)
            
            # Calculate dimensions (max 2 inches wide, maintain aspect ratio)
            max_width = 2 * inch
            max_height = 0.6 * inch
            aspect = img.width / img.height
            
            if aspect > (max_width / max_height):
                sig_width = max_width
                sig_height = max_width / aspect
            else:
                sig_height = max_height
                sig_width = max_height * aspect
            
            # Draw signature image above the line
            p.drawInlineImage(img, 
                            width/4 - sig_width/2, 
                            signature_y + 0.1*inch,
                            width=sig_width, 
                            height=sig_height)
        except Exception as e:
            print(f"Could not load learner signature: {e}")
            # Fallback to printed name
            pass
    
    p.setFont("Helvetica", 11)
    p.setFillColor(colors.black)
    p.drawCentredString(width/4, signature_y - 0.3*inch, learner_name)
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/4, signature_y - 0.5*inch, "Learner")
    
    # Right side - Tutor/Authority Signature
    p.setStrokeColor(primary_color)
    p.line(3*width/4 - 1.2*inch, signature_y, 3*width/4 + 1.2*inch, signature_y)
    
    # Check if tutor has signature image
    if hasattr(enrollment.certification.tutor, 'tutor_profile') and enrollment.certification.tutor.tutor_profile.signature:
        try:
            from PIL import Image
            import urllib.request
            # Download signature from Cloudinary
            signature_url = enrollment.certification.tutor.tutor_profile.signature.url
            img_temp = BytesIO(urllib.request.urlopen(signature_url).read())
            img = Image.open(img_temp)
            
            # Calculate dimensions
            max_width = 2 * inch
            max_height = 0.6 * inch
            aspect = img.width / img.height
            
            if aspect > (max_width / max_height):
                sig_width = max_width
                sig_height = max_width / aspect
            else:
                sig_height = max_height
                sig_width = max_height * aspect
            
            # Draw signature image above the line
            p.drawInlineImage(img, 
                            3*width/4 - sig_width/2, 
                            signature_y + 0.1*inch,
                            width=sig_width, 
                            height=sig_height)
        except Exception as e:
            print(f"Could not load tutor signature: {e}")
            # Fallback to printed name
            pass
    
    tutor_name = f"{enrollment.certification.tutor.first_name} {enrollment.certification.tutor.last_name}"
    if not tutor_name.strip():
        tutor_name = enrollment.certification.tutor.username
    
    p.setFont("Helvetica", 11)
    p.setFillColor(colors.black)
    p.drawCentredString(3*width/4, signature_y - 0.3*inch, tutor_name)
    p.setFont("Helvetica-Oblique", 9)
    p.setFillColor(colors.grey)
    p.drawCentredString(3*width/4, signature_y - 0.5*inch, "Course Instructor")
    
    # Footer - Platform name and certificate number
    p.setFont("Helvetica-Bold", 14)
    p.setFillColor(primary_color)
    p.drawCentredString(width/2, 1.1*inch, "EduTech Learning Platform")
    
    p.setFont("Helvetica", 10)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/2, 0.8*inch, "Computer Networking and Hardware Maintenance")
    
    # Generate unique certificate number first
    import random
    import string
    timestamp = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    cert_number = f"CERT-{timestamp}-{random_str}"
    
    p.setFont("Helvetica", 9)
    p.setFillColor(colors.grey)
    p.drawCentredString(width/2, 0.5*inch, f"Certificate Number: {cert_number}")
    
    # Finish PDF
    p.showPage()
    p.save()
    
    # Get PDF bytes
    pdf_bytes = buffer.getvalue()
    buffer.close()
    
    # Upload to Cloudinary
    filename = f"certificate_{cert_number}.pdf"
    
    try:
        # Upload PDF to Cloudinary
        upload_result = cloudinary.uploader.upload(
            pdf_bytes,
            resource_type="raw",  # Important: use "raw" for PDFs
            public_id=f"certificates/{filename}",
            format="pdf"
        )
        
        # Create certificate record with Cloudinary URL
        certificate = Certificate.objects.create(
            enrollment=enrollment,
            certificate_number=cert_number
        )
        
        # Store the Cloudinary URL
        certificate.certificate_file = upload_result['secure_url']
        certificate.save()
        
        print(f"✅ Certificate uploaded to Cloudinary: {upload_result['secure_url']}")
        
        return certificate
        
    except Exception as e:
        print(f"❌ Error uploading certificate to Cloudinary: {str(e)}")
        import traceback
        traceback.print_exc()
        
        # Fallback: Create certificate record without file
        certificate = Certificate.objects.create(
            enrollment=enrollment,
            certificate_number=cert_number
        )
        return certificate


def send_certificate_email(enrollment, certificate):
    """
    Send certificate to learner's email - CLOUDINARY VERSION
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
    
    # Attach certificate PDF from Cloudinary if available
    if certificate.certificate_file:
        try:
            import urllib.request
            # Download PDF from Cloudinary
            pdf_data = urllib.request.urlopen(certificate.certificate_file).read()
            email.attach(
                f"certificate_{certificate.certificate_number}.pdf",
                pdf_data,
                'application/pdf'
            )
        except Exception as e:
            print(f"Could not attach certificate to email: {e}")
    
    try:
        email.send()
        return True
    except Exception as e:
        print(f"Error sending certificate email: {e}")
        return False