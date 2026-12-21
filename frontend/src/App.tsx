import './App.css'
import Header from "./components/Header"
import BottomNavigation from "./components/BottomNavigation"
import { useState, useEffect } from "react"
import MonitorsPanel from "./panels/MonitorsPanel"
import MonitorCreatePanel from "./panels/MonitorCreatePanel"
import { API_HOST, API_PORT } from "./constants"

declare global {
  interface Window {
    WebApp?: {
      initData?: string;
    };
  }
}

function App() {
  const [activePanel, setActivePanel] = useState(1)
  const [monitors, setMonitors] = useState([])

  const initData = window.WebApp?.initData
  if (!initData) {
    console.warn("initData отсутствует — запрос отменен")
    return <div className="background" />
  }

  const syncMonitors = async () => {
    const response = await fetch(
      `http://${API_HOST}:${API_PORT}/monitors`,
      {
          headers: {
            ...(initData && { "X-MAX-Init-Data": initData })
          },
      },
    )

    if (!response.ok) {
      throw new Error(`Ошибка сервера: ${response.status}`)
    }

    const monitors = await response.json()
    setMonitors(monitors)
  }

  useEffect(() => {
    syncMonitors()
  }, [])

  return (
    <div className="background">
      {activePanel == 1 && <Header />}
      {activePanel == 1 && <MonitorsPanel setActivePanel={setActivePanel} monitors={monitors} />}
      {activePanel == 3 && <MonitorCreatePanel setActivePanel={setActivePanel} initData={initData} syncMonitors={syncMonitors} />}
      {[1, 2].includes(activePanel) && <BottomNavigation activePanel={activePanel} setActivePanel={setActivePanel} />}
    </div>
  )
}

export default App
