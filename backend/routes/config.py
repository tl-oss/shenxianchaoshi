from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import SystemConfig
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode
)
from utils.decorators import (
    login_required,
    admin_required,
    transactional
)


class ConfigListResource(Resource):
    @login_required
    def get(self):
        configs = SystemConfig.query.all()
        return success_response({c.config_key: c.config_value for c in configs})


class ConfigResource(Resource):
    @admin_required
    def get(self, key):
        config = SystemConfig.query.filter_by(config_key=key).first()
        if not config:
            return error_response('配置不存在', code=ErrorCode.NOT_FOUND)

        return success_response(config.to_dict())

    @admin_required
    @transactional
    def put(self, key):
        config = SystemConfig.query.filter_by(config_key=key).first()
        if not config:
            return error_response('配置不存在', code=ErrorCode.NOT_FOUND)

        data = request.get_json(silent=True) or {}
        config_value = data.get('config_value', '').strip()
        description = data.get('description', '').strip()

        if config_value:
            config.config_value = config_value
        if description:
            config.description = description

        return success_response(config.to_dict(), '配置更新成功')
