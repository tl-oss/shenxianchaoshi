from flask import Blueprint
from flask_restful import Api
from datetime import datetime

api_bp = Blueprint('api_v1', __name__, url_prefix='/api/v1')
api = Api(api_bp)


@api_bp.route('/')
def api_index():
    from utils.response import success_response, make_api_response
    return make_api_response(success_response({
        'name': 'Fresh Market API v1',
        'version': '1.0.0',
        'status': 'running',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }))


def register_routes():
    from routes.auth import (
        LoginResource,
        RegisterResource,
        LogoutResource,
        RefreshTokenResource,
        ChangePasswordResource,
        ResetPasswordResource,
        UserInfoResource
    )
    from routes.user import (
        UserListResource,
        UserResource,
        UserStatusResource,
        UserOrdersResource
    )
    from routes.category import (
        CategoryListResource,
        CategoryResource
    )
    from routes.product import (
        ProductListResource,
        ProductResource,
        ProductStatusResource,
        ProductRecommendResource,
        ProductBatchResource,
        ProductImageResource,
        ProductImportResource,
        ProductInventoryResource
    )
    from routes.cart import (
        CartListResource,
        CartResource,
        CartClearResource,
        CartSelectedResource,
        CartTotalResource
    )
    from routes.order import (
        OrderListResource,
        OrderResource,
        OrderPayResource,
        OrderCancelResource,
        OrderRefundResource,
        OrderCompleteResource,
        OrderReviewResource,
        OrderReceiptResource,
        OrderStatusResource
    )
    from routes.inventory import (
        InventoryLogListResource,
        InventoryInResource,
        InventoryOutResource,
        InventoryCheckResource,
        InventoryLossResource,
        InventoryWarningResource,
        InventoryExpiryResource,
        InventoryStatisticsResource as InvLogStatsResource
    )
    from routes.delivery import (
        DeliveryListResource,
        DeliveryResource,
        DeliveryAcceptResource,
        DeliveryPickupResource,
        DeliveryCompleteResource,
        DeliveryLocationResource,
        DeliveryMineResource,
        DeliveryStatisticsResource as DelivStatsResource
    )
    from routes.coupon import (
        CouponListResource,
        CouponResource,
        CouponReceiveResource,
        CouponMyResource,
        CouponAvailableResource
    )
    from routes.member import (
        MemberInfoResource,
        MemberPointsResource,
        MemberBalanceResource,
        MemberRechargeResource,
        MemberConsumptionResource,
        MemberLevelResource
    )
    from routes.statistics import (
        DashboardResource,
        SalesStatisticsResource,
        ProductStatisticsResource,
        UserStatisticsResource,
        MerchantStatisticsResource,
        DeliveryStatisticsResource as StatsDeliveryResource,
        InventoryStatisticsResource as StatsInventoryResource,
        ReportResource
    )
    from routes.review import (
        ReviewListResource,
        ReviewResource,
        ReviewReplyResource
    )
    from routes.favorite import (
        FavoriteListResource,
        FavoriteResource,
        FavoriteCheckResource
    )
    from routes.config import (
        ConfigListResource,
        ConfigResource
    )

    api.add_resource(LoginResource, '/auth/login')
    api.add_resource(RegisterResource, '/auth/register')
    api.add_resource(LogoutResource, '/auth/logout')
    api.add_resource(RefreshTokenResource, '/auth/refresh')
    api.add_resource(ChangePasswordResource, '/auth/password/change')
    api.add_resource(ResetPasswordResource, '/auth/password/reset')
    api.add_resource(UserInfoResource, '/auth/userinfo')

    api.add_resource(UserListResource, '/users')
    api.add_resource(UserResource, '/users/<int:id>')
    api.add_resource(UserStatusResource, '/users/<int:id>/status')
    api.add_resource(UserOrdersResource, '/users/<int:id>/orders')

    api.add_resource(CategoryListResource, '/categories')
    api.add_resource(CategoryResource, '/categories/<int:id>')

    api.add_resource(ProductListResource, '/products')
    api.add_resource(ProductResource, '/products/<int:id>')
    api.add_resource(ProductStatusResource, '/products/<int:id>/status')
    api.add_resource(ProductRecommendResource, '/products/<int:id>/recommend')
    api.add_resource(ProductBatchResource, '/products/batch')
    api.add_resource(ProductImageResource, '/products/<int:id>/image')
    api.add_resource(ProductImportResource, '/products/import')
    api.add_resource(ProductInventoryResource, '/products/<int:id>/inventory')

    api.add_resource(CartListResource, '/cart')
    api.add_resource(CartResource, '/cart/<int:id>')
    api.add_resource(CartClearResource, '/cart/clear')
    api.add_resource(CartSelectedResource, '/cart/selected')
    api.add_resource(CartTotalResource, '/cart/total')

    api.add_resource(OrderListResource, '/orders')
    api.add_resource(OrderResource, '/orders/<int:id>')
    api.add_resource(OrderPayResource, '/orders/<int:id>/pay')
    api.add_resource(OrderCancelResource, '/orders/<int:id>/cancel')
    api.add_resource(OrderRefundResource, '/orders/<int:id>/refund')
    api.add_resource(OrderCompleteResource, '/orders/<int:id>/complete')
    api.add_resource(OrderReviewResource, '/orders/<int:id>/review')
    api.add_resource(OrderReceiptResource, '/orders/<int:id>/receipt')
    api.add_resource(OrderStatusResource, '/orders/<int:id>/status')

    api.add_resource(InventoryLogListResource, '/inventory/logs')
    api.add_resource(InventoryInResource, '/inventory/in')
    api.add_resource(InventoryOutResource, '/inventory/out')
    api.add_resource(InventoryCheckResource, '/inventory/check')
    api.add_resource(InventoryLossResource, '/inventory/loss')
    api.add_resource(InventoryWarningResource, '/inventory/warning')
    api.add_resource(InventoryExpiryResource, '/inventory/expiry')
    api.add_resource(InvLogStatsResource, '/inventory/statistics', endpoint='inv_log_stats')

    api.add_resource(DeliveryListResource, '/deliveries')
    api.add_resource(DeliveryResource, '/deliveries/<int:id>')
    api.add_resource(DeliveryAcceptResource, '/deliveries/<int:id>/accept')
    api.add_resource(DeliveryPickupResource, '/deliveries/<int:id>/pickup')
    api.add_resource(DeliveryCompleteResource, '/deliveries/<int:id>/complete')
    api.add_resource(DeliveryLocationResource, '/deliveries/<int:id>/location')
    api.add_resource(DeliveryMineResource, '/deliveries/mine')
    api.add_resource(DelivStatsResource, '/deliveries/statistics', endpoint='delivery_stats')

    api.add_resource(CouponListResource, '/coupons')
    api.add_resource(CouponResource, '/coupons/<int:id>')
    api.add_resource(CouponReceiveResource, '/coupons/<int:id>/receive')
    api.add_resource(CouponMyResource, '/coupons/my')
    api.add_resource(CouponAvailableResource, '/coupons/available')

    api.add_resource(MemberInfoResource, '/member/info')
    api.add_resource(MemberPointsResource, '/member/points')
    api.add_resource(MemberBalanceResource, '/member/balance')
    api.add_resource(MemberRechargeResource, '/member/recharge')
    api.add_resource(MemberConsumptionResource, '/member/consumption')
    api.add_resource(MemberLevelResource, '/member/level')

    api.add_resource(DashboardResource, '/statistics/dashboard')
    api.add_resource(SalesStatisticsResource, '/statistics/sales')
    api.add_resource(ProductStatisticsResource, '/statistics/products')
    api.add_resource(UserStatisticsResource, '/statistics/users')
    api.add_resource(MerchantStatisticsResource, '/statistics/merchants')
    api.add_resource(StatsDeliveryResource, '/statistics/delivery', endpoint='stats_delivery')
    api.add_resource(StatsInventoryResource, '/statistics/inventory', endpoint='stats_inventory')
    api.add_resource(ReportResource, '/statistics/report')

    api.add_resource(ReviewListResource, '/reviews')
    api.add_resource(ReviewResource, '/reviews/<int:id>')
    api.add_resource(ReviewReplyResource, '/reviews/<int:id>/reply')

    api.add_resource(FavoriteListResource, '/favorites')
    api.add_resource(FavoriteResource, '/favorites/<int:id>')
    api.add_resource(FavoriteCheckResource, '/favorites/check/<int:product_id>')

    api.add_resource(ConfigListResource, '/configs')
    api.add_resource(ConfigResource, '/configs/<key>')


register_routes()
