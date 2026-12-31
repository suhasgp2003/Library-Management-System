from django.contrib.auth import views as auth_views
from django.urls import path
from . import views
from .forms import AccountPasswordResetForm, AccountSetPasswordForm

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('accounts/register/', views.register, name='register'),
    path('accounts/password-change/', auth_views.PasswordChangeView.as_view(template_name='registration/password_change.html'), name='password_change'),
    path('accounts/password-change/done/', auth_views.PasswordChangeDoneView.as_view(template_name='registration/account_password_updated.html'), name='password_change_done'),
    path('accounts/password-reset/', auth_views.PasswordResetView.as_view(
        template_name='manage_form.html',
        form_class=AccountPasswordResetForm,
        email_template_name='registration/account_reset_email.txt',
        subject_template_name='registration/account_reset_subject.txt',
        extra_context={'heading': 'Reset your password', 'description': 'Enter the email address on your library account.', 'submit_label': 'Send reset link'},
    ), name='password_reset'),
    path('accounts/password-reset/sent/', auth_views.PasswordResetDoneView.as_view(
        template_name='registration/account_reset_message.html',
        extra_context={'heading': 'Check your email', 'description': 'If an account uses that address, a reset link is on its way. Check your spam folder, or ask the librarian for help.', 'link_name': 'login', 'link_label': 'Back to sign in'},
    ), name='password_reset_done'),
    path('accounts/password-reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='registration/account_reset_confirm.html',
        form_class=AccountSetPasswordForm,
        extra_context={'heading': 'Choose a new password', 'submit_label': 'Save new password'},
    ), name='password_reset_confirm'),
    path('accounts/password-reset/complete/', auth_views.PasswordResetCompleteView.as_view(
        template_name='registration/account_reset_message.html',
        extra_context={'heading': 'Password updated', 'description': 'You can now sign in with your new password.', 'link_name': 'login', 'link_label': 'Sign in'},
    ), name='password_reset_complete'),
    path('books/', views.books, name='books'),
    path('books/isbn-lookup/', views.isbn_lookup, name='isbn_lookup'),
    path('books/add/', views.book_edit, name='book_add'),
    path('books/<int:book_id>/edit/', views.book_edit, name='book_edit'),
    path('books/<int:book_id>/archive/', views.book_archive, name='book_archive'),
    path('books/<int:book_id>/restore/', views.book_restore, name='book_restore'),
    path('students/', views.students, name='students'),
    path('students/add/', views.student_edit, name='student_add'),
    path('students/<int:student_id>/edit/', views.student_edit, name='student_edit'),
    path('students/<int:student_id>/archive/', views.student_archive, name='student_archive'),
    path('students/<int:student_id>/restore/', views.student_restore, name='student_restore'),
    path('issue/<int:book_id>/', views.issue_book, name='issue_book'),
    path('return/<int:book_id>/', views.return_book, name='return_book'),
    path('book-history/<int:book_id>/', views.book_history, name='book_history'),
    path('loans/', views.loans, name='loans'),
    path('loans/<int:loan_id>/return/', views.loan_return, name='loan_return'),
    path('reservations/', views.reservations, name='reservations'),
    path('books/<int:book_id>/reserve/', views.reserve_book, name='reserve_book'),
    path('reservations/<int:reservation_id>/cancel/', views.reservation_cancel, name='reservation_cancel'),
]
