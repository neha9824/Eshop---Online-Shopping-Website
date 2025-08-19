"""
URL configuration for Eshop project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from ShopStore import views
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [                                                                                                                                                                                                                             
  
    path('master/', views.master, name='master'),
    path('', views.Index, name='index'),
    path('signup/', views.signup, name='signup'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('logout/', views.logout_view, name='logout'),
    path('checkout/', views.checkout, name='checkout'),
    path('account/', views.account, name='account'),
    path('profile/', views.profile, name='profile'),
    path('manage-products/', views.manage_products, name='manage_products'),
    path('add-product/', views.add_product, name='add_product'),
    path('edit-product/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete-product/<int:product_id>/', views.delete_product, name='delete_product'),
    path('bulk-delete-products/', views.bulk_delete_products, name='bulk_delete_products'),
    path('cart/add/<int:id>/', views.add_to_cart, name='add_to_cart'),
    # path('cart/item_clear/<int:id>/', views.item_clear, name='item_clear'),
    path('get-subcategories/', views.get_subcategories, name='get_subcategories'),
    path('cart/item_increment/<int:id>/', views.item_increment, name='item_increment'),
    path('cart/item_decrement/<int:id>/', views.item_decrement, name='item_decrement'),
    path('contact_us/', views.Contact_page, name='contact_page'),
    path('product/', views.Product_Page, name='Product_Page'),
    path('product/<str:id>', views.Product_Detail, name='product_detail'),
    path('search/', views.Search, name='search'),
    path('place-order/', views.place_order, name='place_order'),
    path('order-success/<str:order_id>', views.order_success, name='order_success'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('buy-now/<int:product_id>/', views.buy_now, name='buy_now'),
    path('product/<int:product_id>/quick-view/', views.quick_view, name='quick_view'),
    path('product/<int:product_id>/compare/', views.add_to_compare, name='add_to_compare'),
    path('product/<int:product_id>/reviews/', views.customer_reviews, name='customer_reviews'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('search/', views.Search, name='search'),
    path('admin/', admin.site.urls),
    path('master/',views.master,name='master'),
    path('',views.Index,name='index'),
    path('signup/', views.signup, name='signup'),
    path('accounts/',include('django.contrib.auth.urls')),
    path('logout/', views.logout_view, name='logout'),
    path('checkout/',views.checkout,name='checkout'),
    path('account/',views.account,name='account'),
    path('profile/', views.profile, name='profile'),
   
    #addtocart
    # path('cart/add/<int:id>/',views.cart_add,name='cart_add'), 
    # path('cart/item_clear/<int:id>/',views.item_clear,name='item_clear'),
    path('cart/item_increment/<int:id>/',views.item_increment,name='item_increment'),
    path('cart/item_decrement/<int:id>/',views.item_decrement,name='item_decrement'),
    # path('cart/cart_clear/',views.cart_clear,name='cart_clear'),
    path('cart/cart-detail/',views.cart_detail,name='cart_detail'),
    path('compare_view/', views.compare_view, name='compare_view'),
    
    path('contact_us/',views.Contact_page,name='contact_page'),
    #path('remove_order_item/<int:item_id>/', views.remove_order_item, name='remove_order_item'), 
    #path('order_detail/', views.order_detail, name='order_detail'), # Ensure this points to your order detail view
    path('remove_from_cart/<int:id>/', views.remove_from_cart, name='remove_from_cart'),
    path('product/',views.Product_Page,name='Product_Page'),
    path('product/<str:id>',views.Product_Detail,name='product_detail'),
    path('search/',views.Search,name='search'),
    path('order/',views.My_order, name='Your_order'),
    path('wishlist/remove/<int:item_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('place-order/',views.place_order,name='place_order'),
    path('order-success/<str:order_id>',views.order_success, name='order_success'), # Corrected spelling here
    #path('add_to_order/',views.add_to_order,name='add_to_order'),
    # path('order-summary/',views.order_summary,name='order_summary')
    # path('account/edit/', views.edit_profile, name='edit_profile'),

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

