# from django.urls import path, include
# from .import views as vs
# urlpatterns = [
#     path("", vs.landing_page, name="home")
# ]


from django.urls import path 
from .import views as vw

urlpatterns = [
    path('register/', vw.register_user, name='register'),
    path('login/', vw. login_page, name='custom_login'),
    path('user_profile/', vw. user_profile, name='user_profile'),
    path('update_profile/', vw. update_profile, name='update_profile'),
    path('change_password/', vw. change_password, name='change_password'),
    path('logout/', vw. logout_view, name='logout_out')
    # path('login/', vw. login_page, name='custom_login'),
]
