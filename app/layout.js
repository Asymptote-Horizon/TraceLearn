import '../public/style.css'

export const metadata = { title: 'TraceLearn | Assessment review' }

export default function Layout({ children }) {
  // Some browser extensions inject location on body before React hydrates.
  return <html lang="en"><body suppressHydrationWarning>{children}</body></html>
}
import '../public/review.css'

import '../public/studio.css'
