from django.urls import path

from . import csv_views, owner_views, views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("products/", views.product_list, name="product_list"),
    path("products/add/", views.product_add, name="product_add"),
    path("products/<int:pk>/edit/", views.product_edit, name="product_edit"),
    path("suppliers/", views.supplier_list, name="supplier_list"),
    path("suppliers/add/", views.supplier_add, name="supplier_add"),
    path("receive/", views.receive, name="receive"),
    path("issue/", views.issue, name="issue"),
    path("alerts/low-stock/", views.alerts_low_stock, name="alerts_low_stock"),
    path("alerts/near-expiry/", views.alerts_near_expiry, name="alerts_near_expiry"),
    path("alerts/expired/", views.alerts_expired, name="alerts_expired"),
    path("adjust/", owner_views.adjust, name="adjust"),
    path("write-off/", owner_views.write_off, name="write_off"),
    path("return-to-supplier/", owner_views.return_to_supplier, name="return_to_supplier"),
    path("history/", owner_views.movement_history, name="movement_history"),
    path("batches/<int:pk>/", owner_views.batch_detail, name="batch_detail"),
    path("csv/", csv_views.csv_tools, name="csv_tools"),
    path("csv/import/", csv_views.csv_import, name="csv_import"),
    path("csv/export/products/", csv_views.export_products, name="export_products"),
    path("csv/export/batches/", csv_views.export_batches, name="export_batches"),
    path("csv/export/movements/", csv_views.export_movements, name="export_movements"),
]
