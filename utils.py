import json
import logging.config
import os
from configparser import ConfigParser

import pymongo
from cassandra.auth import PlainTextAuthProvider
from cassandra.cluster import Cluster
from pymysql import connect


class Utils:

    @staticmethod
    def get_config():
        cf = ConfigParser()
        properties = os.path.join(os.path.dirname(__file__), "config")
        cf.read(properties)
        return cf

    @staticmethod
    def get_sql(key):
        sql = open(os.path.abspath('sql.json'), 'r')
        tables = json.loads(sql.read())
        sql.close()
        return tables[key]

    @staticmethod
    def mk_folder(path):
        path = path.strip()
        if not os.path.exists(path):
            os.makedirs(path)
            print("make folder %s success." % path)
        else:
            print("folder %s exists." % path)

    @staticmethod
    def get_log(file_name):
        pro_dir_path = os.path.dirname(__file__)
        log_conf = os.path.join(pro_dir_path, "logging")
        log_path = os.path.join(pro_dir_path, "log")
        Utils.mk_folder(log_path)
        # ("...deal.log", "a", 20 * 1024 * 1024, 20)
        rotate_handler_arg = ('("' + (os.path.join(log_path, file_name.replace(".py", ".log"))) +
                              '", "a", 20 * 1024 * 1024, 20)')
        log_default = {"args": rotate_handler_arg}
        logging.config.fileConfig(log_conf, defaults=log_default)
        logger = logging.getLogger()
        return logger


class DataBase:
    @staticmethod
    def get_mysql_conn():
        config = Utils.get_config()
        host = config.get("mysql", "host")
        port = config.get("mysql", "port")
        username = config.get("mysql", "username")
        password = config.get("mysql", "password")
        database = config.get("mysql", "database")
        conn = connect(
            host=host,
            port=int(port),
            user=username,
            passwd=password,
            db=database,
            charset="utf8",
        )
        return conn

    @staticmethod
    def get_cassandra_conn():
        config = Utils.get_config()
        host = config.get("cassandra", "host")
        port = config.get("cassandra", "port")
        username = config.get("cassandra", "username")
        password = config.get("cassandra", "password")
        auth_provider = PlainTextAuthProvider(
            username=username, password=password)
        cluster = Cluster(
            contact_points=[host, ], port=int(port), auth_provider=auth_provider)
        return cluster

    @staticmethod
    def get_coreserver_mongodb_conn():
        config = Utils.get_config()
        host = config.get("mongodb", "host")
        port = config.get("mongodb", "port")
        username = config.get("mongodb", "coreserver.username")
        password = config.get("mongodb", "coreserver.password")
        myclient = pymongo.MongoClient(host=host, port=int(port))
        core = myclient.admin
        core.authenticate(username, password)
        return myclient

    @staticmethod
    def get_traccess_mongodb_conn():
        config = Utils.get_config()
        host = config.get("mongodb", "host")
        port = config.get("mongodb", "port")
        username = config.get("mongodb", "traccess.username")
        password = config.get("mongodb", "traccess.password")
        myclient = pymongo.MongoClient(host=host, port=int(port))
        core = myclient.admin
        core.authenticate(username, password)
        return myclient


class HttpConfig:
    @staticmethod
    def get_idm_request_conf():
        config = Utils.get_config()
        host = config.get("idm", "host")
        path = config.get("idm", "path")
        url = "".join((host, path))
        super_roleid = config.get("idm", "super.roleid")
        service_id = config.get("idm", "service.id")
        service_secret = config.get("idm", "service.secret")
        payload = {
            "roleIds": [super_roleid],
            "countryCode": "CN"
        }
        headers = {
            "serviceId": service_id,
            "serviceSecret": service_secret,
            "Content-Type": "application/json"
        }
        return url, headers, payload

    @staticmethod
    def get_license_request_conf(api):
        config = Utils.get_config()
        host = config.get("license", "host")
        cerate_path = config.get("license", "create.license.path")
        bind_path = config.get("license", "bind.license.path")
        service_id = config.get("license", "service.id")
        service_secret = config.get("license", "service.secret")
        headers = {
            "accountId": "",
            "serviceId": service_id,
            "serviceSecret": service_secret,
            "Content-Type": "application/json"
        }
        payload = {}
        if api == "create_license":
            url = "".join((host, cerate_path))
            return url, headers, payload
        elif api == "bind_license":
            url = "".join((host, bind_path))
            return url, headers, payload
        else:
            print("no match api")
            return None


class Common:
    @staticmethod
    def get_aes_config():
        config = Utils.get_config()
        secret_key = config.get("common", "aes.base64.secret.key")
        init_vector = config.get("common", "init.vector")
        return secret_key, init_vector
