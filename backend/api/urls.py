from django.urls import path

from api.views.branch_view import BranchListAPIView
from api.views.table_view import TableListAPIView, AvailableTableAPIView
from api.views.reservation_view import ReservationListCreateAPIView, ReservationCheckInAPIView, ReservationCancelAPIView
from api.views.order_view import OrderListCreateAPIView, OrderStatusUpdateAPIView, KitchenOrderListAPIView, KitchenOrderStatusUpdateAPIView
from api.views.meal_view import MealListCreateAPIView
from api.views.meal_item_view import MealItemListCreateAPIView
from api.views.bill_view import BillListCreateAPIView
from api.views.payment_view import PaymentCreateAPIView
from api.views.dashboard_view import DashboardAPIView
from api.views.notification_view import NotificationListAPIView
from audit.views import AuditLogListAPIView
from api.views.report_view import (
    DailyReportAPIView,
    WeeklyReportAPIView,
    MonthlyReportAPIView,
    YearlyReportAPIView,
    TopItemsReportAPIView,
    PeakHoursReportAPIView,
    MostReservedTablesReportAPIView,
)
from inventory.views import (
    InventoryItemListCreateAPIView,
    InventoryItemRetrieveUpdateDestroyAPIView,
    LowStockListAPIView,
    MenuItemRecipeListCreateAPIView,
    MenuItemRecipeDestroyAPIView,
    InventoryTransactionListAPIView,
    InventoryTransactionCreateAPIView,
    SupplierListCreateAPIView,
    SupplierRetrieveUpdateDestroyAPIView,
    SupplierOrderListCreateAPIView,
    SupplierOrderRetrieveAPIView,
    SupplierOrderReceiveAPIView,
    DailyConsumptionReportAPIView,
)


urlpatterns = [
    path(
        'branches/',
        BranchListAPIView.as_view(),
        name='branch-list'
    ),

    path(
        'tables/',
        TableListAPIView.as_view(),
        name='table-list'
    ),

    path(
        'tables/available/',
        AvailableTableAPIView.as_view(),
        name='available-tables'
    ),

    path(
        'reservations/',
        ReservationListCreateAPIView.as_view(),
        name='reservation-list-create'
    ),

    path(
        "reservations/<int:pk>/checkin/",
        ReservationCheckInAPIView.as_view(),
        name='reservation-check-in'
    ),

    path(
        "reservations/<int:pk>/cancel/",
        ReservationCancelAPIView.as_view(),
        name='reservation-cancel'
    ),

    path(
        'orders/',
        OrderListCreateAPIView.as_view(),
        name='order-list-create'
    ),

    path(
        "orders/<int:pk>/status/",
        OrderStatusUpdateAPIView.as_view(),
        name='order-status-update'
    ),

    path(
        'meals/',
        MealListCreateAPIView.as_view(),
        name='meal-list-create'
    ),

    path(
        'meal-items/',
        MealItemListCreateAPIView.as_view(),
        name='meal-item-list-create'
    ),

    path(
        'bills/',
        BillListCreateAPIView.as_view(),
        name='bill-list-create'
    ),

    path(
        'payments/',
        PaymentCreateAPIView.as_view(),
        name='payment-list-create'
    ),

    path(
        'kitchen/orders/',
        KitchenOrderListAPIView.as_view(),
        name='kitchen-orders'
    ),

    path(
        'kitchen/orders/<int:pk>/status/',
        KitchenOrderStatusUpdateAPIView.as_view(),
        name='kitchen-order-status'
    ),

    path(
        'reports/daily/',
        DailyReportAPIView.as_view(),
        name='report-daily'
    ),

    path(
        'reports/monthly/',
        MonthlyReportAPIView.as_view(),
        name='report-monthly'
    ),

    path(
        'reports/yearly/',
        YearlyReportAPIView.as_view(),
        name='report-yearly'
    ),

    path(
        'reports/weekly/',
        WeeklyReportAPIView.as_view(),
        name='report-weekly'
    ),

    path(
        'reports/top-items/',
        TopItemsReportAPIView.as_view(),
        name='report-top-items'
    ),

    path(
        'reports/peak-hours/',
        PeakHoursReportAPIView.as_view(),
        name='report-peak-hours'
    ),

    path(
        'reports/most-reserved-tables/',
        MostReservedTablesReportAPIView.as_view(),
        name='report-most-reserved-tables'
    ),

    path(
        'audit-logs/',
        AuditLogListAPIView.as_view(),
        name='audit-log-list'
    ),

    path(
        'notifications/',
        NotificationListAPIView.as_view(),
        name='notification-list'
    ),

    path(
        'dashboard/',
        DashboardAPIView.as_view(),
        name='dashboard'
    ),

    # Inventory
    path(
        'inventory/items/',
        InventoryItemListCreateAPIView.as_view(),
        name='inventory-item-list-create'
    ),

    path(
        'inventory/items/<int:pk>/',
        InventoryItemRetrieveUpdateDestroyAPIView.as_view(),
        name='inventory-item-detail'
    ),

    path(
        'inventory/items/low-stock/',
        LowStockListAPIView.as_view(),
        name='inventory-low-stock'
    ),

    path(
        'inventory/recipes/',
        MenuItemRecipeListCreateAPIView.as_view(),
        name='inventory-recipe-list-create'
    ),

    path(
        'inventory/recipes/<int:pk>/',
        MenuItemRecipeDestroyAPIView.as_view(),
        name='inventory-recipe-delete'
    ),

    path(
        'inventory/transactions/',
        InventoryTransactionListAPIView.as_view(),
        name='inventory-transaction-list'
    ),

    path(
        'inventory/transactions/create/',
        InventoryTransactionCreateAPIView.as_view(),
        name='inventory-transaction-create'
    ),

    path(
        'inventory/suppliers/',
        SupplierListCreateAPIView.as_view(),
        name='inventory-supplier-list-create'
    ),

    path(
        'inventory/suppliers/<int:pk>/',
        SupplierRetrieveUpdateDestroyAPIView.as_view(),
        name='inventory-supplier-detail'
    ),

    path(
        'inventory/supplier-orders/',
        SupplierOrderListCreateAPIView.as_view(),
        name='inventory-supplier-order-list-create'
    ),

    path(
        'inventory/supplier-orders/<int:pk>/',
        SupplierOrderRetrieveAPIView.as_view(),
        name='inventory-supplier-order-detail'
    ),

    path(
        'inventory/supplier-orders/<int:pk>/receive/',
        SupplierOrderReceiveAPIView.as_view(),
        name='inventory-supplier-order-receive'
    ),

    path(
        'inventory/consumption/daily/',
        DailyConsumptionReportAPIView.as_view(),
        name='inventory-consumption-daily'
    ),
]
