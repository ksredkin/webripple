import './App.css'
import Header from "./components/Header"
import BottomNavigation from "./components/BottomNavigation"
import { useState, useEffect } from "react"
import MonitorsPanel from "./panels/MonitorsPanel"
import MonitorCreatePanel from "./panels/MonitorCreatePanel"
import { API_HOST, API_PORT } from "./constants"
import MonitorPanel from "./panels/MonitorPanel"
import ConfirmationMenu, { type ConfirmationButtonType } from "./components/ConfirmationMenu"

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
  const [currentMonitor, setCurrentMonitor] = useState<number | null>(null)

  const [isConfirmationMenuOpen, setIsConfirmationMenuOpen] = useState(false)
  const [onConfirmationMenuConfirm, setOnConfirmationMenuConfirm] = useState<() => void | Promise<void>>(() => {})
  const [confirmationMenuTitle, setConfirmationMenuTitle] = useState("Подтвердите действие")
  const [confirmationMenuDescription, setConfirmationMenuDescription] = useState("Вы уверены, что хотите выполнить это действие?")
  const [confirmationMenuConfirmText, setConfirmationMenuConfirmText] = useState("Подтвердить")
  const [confirmationMenuConfirmButtonType, setConfirmationMenuConfirmButtonType] = useState<ConfirmationButtonType>("danger")
  const [confirmationMenuSurfaceColor] = useState("var(--surface)")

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

  const deleteMonitor = async (monitorId: number) => {
    const response = await fetch(
      `http://${API_HOST}:${API_PORT}/monitors/${monitorId}`,
      {
        method: "DELETE",
        headers: {
          "X-MAX-Init-Data": initData,
        },
      },
    )

    if (!response.ok) {
      throw new Error(`Ошибка сервера: ${response.status}`)
    }

    await syncMonitors()
    setActivePanel(1)
  }

  const confirmDeleteMonitor = (monitorId: number, monitorName: string) => {
    setConfirmationMenuTitle("Удалить монитор?")
    setConfirmationMenuDescription(`Вы уверены, что хотите удалить монитор «${monitorName}»?`)
    setConfirmationMenuConfirmText("Удалить")
    setConfirmationMenuConfirmButtonType("danger")
    setOnConfirmationMenuConfirm(() => () => deleteMonitor(monitorId))
    setIsConfirmationMenuOpen(true)
  }

  const confirmLeaveMonitor = () => {
    setConfirmationMenuTitle("Есть несохранённые изменения")
    setConfirmationMenuDescription("Вы уверены, что хотите выйти без сохранения?")
    setConfirmationMenuConfirmText("Выйти без сохранения")
    setConfirmationMenuConfirmButtonType("danger")
    setOnConfirmationMenuConfirm(() => () => setActivePanel(1))
    setIsConfirmationMenuOpen(true)
  }

  useEffect(() => {
    syncMonitors()
    const interval = setInterval(() => {syncMonitors()}, 1000)

    return clearInterval(interval)
  }, [])

  return (
    <div className="background">
      {activePanel == 1 && <Header />}
      {activePanel == 1 && <MonitorsPanel setActivePanel={setActivePanel} monitors={monitors} setCurrentMonitor={setCurrentMonitor} />}
      {activePanel == 3 && <MonitorCreatePanel setActivePanel={setActivePanel} initData={initData} syncMonitors={syncMonitors} onBackWithUnsavedChanges={confirmLeaveMonitor} />}
      {activePanel == 4 && <MonitorPanel syncMonitors={syncMonitors} initData={initData} monitors={monitors} currentMonitor={currentMonitor} setActivePanel={setActivePanel} onDeleteMonitor={confirmDeleteMonitor} onBackWithUnsavedChanges={confirmLeaveMonitor} />}
      {[1, 2].includes(activePanel) && <BottomNavigation activePanel={activePanel} setActivePanel={setActivePanel} />}
      <ConfirmationMenu
        isOpen={isConfirmationMenuOpen}
        onOpenChange={setIsConfirmationMenuOpen}
        onConfirm={onConfirmationMenuConfirm}
        title={confirmationMenuTitle}
        description={confirmationMenuDescription}
        confirmText={confirmationMenuConfirmText}
        confirmButtonType={confirmationMenuConfirmButtonType}
        surfaceColor={confirmationMenuSurfaceColor}
      />
    </div>
  )
}

export default App
