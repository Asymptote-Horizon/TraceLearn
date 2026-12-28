const api = (process.env.FOLIO_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
export default {
  turbopack: { root: process.cwd() },
  outputFileTracingRoot: process.cwd(),
  ...(process.env.TRACELEARN_EXPORT === '1' ? {output:'export'} : {
    async rewrites() {
      return [{ source: '/api/:path*', destination: api + '/api/:path*' }]
    }
  })
}
