import axios from 'axios'
import { ElMessage } from 'element-plus'

const request = axios.create({
    baseURL: 'http://localhost:8080/api',
    withCredentials: true,
    timeout: 5000
})

// Request interceptor
request.interceptors.request.use(config => {
    config.headers['Content-Type'] = 'application/json;charset=utf-8';
    return config
}, error => {
    return Promise.reject(error)
})

// Response interceptor
request.interceptors.response.use(response => {
    let res = response.data;
    if (response.config.responseType === 'blob') {
        return res
    }
    if (typeof res === 'string') {
        res = res ? JSON.parse(res) : res
    }
    if (res.code !== '200') {
        if (res.code === '401') {
            sessionStorage.removeItem('user')
            if (location.pathname !== '/login') {
                location.href = '/login'
            }
        }
        ElMessage.error(res.msg || '错误')
        return Promise.reject(new Error(res.msg || '错误'))
    }
    return res
}, error => {
    if (error?.response?.status === 401) {
        sessionStorage.removeItem('user')
        if (location.pathname !== '/login') {
            location.href = '/login'
        }
        return Promise.reject(error)
    }
    let { message } = error;
    if (message == "Network Error") {
        message = "后端接口连接异常";
    } else if (message.includes("timeout")) {
        message = "系统接口请求超时";
    } else if (message.includes("Request failed with status code")) {
        message = "系统接口 " + message.substr(message.length - 3) + " 异常";
    }
    ElMessage.error(message)
    return Promise.reject(error)
})

export default request
