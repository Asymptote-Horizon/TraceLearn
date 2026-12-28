const required = require('./package.json').dependencies.next
const current = require('next/package.json').version
if (current !== required) {
  console.error('Expected Next.js '+required+', found '+current+'. Run npm install first.')
  process.exit(1)
}
