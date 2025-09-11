import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'
import ExamplesPage from './pages/Examples.tsx'
import { createBrowserRouter, RouterProvider } from 'react-router-dom'
import { Theme, ThemePanel } from '@radix-ui/themes'
import '@radix-ui/themes/styles.css'

const router = createBrowserRouter([
  { path: '/', element: <App /> },
  { path: '/examples', element: <ExamplesPage /> }
])

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Theme
      appearance="light"
      accentColor="grass"
      grayColor="slate"
      scaling="95%"
      radius="large"
    >
      <RouterProvider router={router} />
    </Theme>
  </StrictMode>
)
