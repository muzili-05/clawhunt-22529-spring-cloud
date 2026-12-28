import {defineConfig} from 'vite'
import vue from '@vitejs/plugin-vue'
const gateway=process.env.GATEWAY_URL || 'http://127.0.0.1:8080'
export default defineConfig({plugins:[vue()],server:{proxy:{'/api':gateway}},preview:{proxy:{'/api':gateway}}})
