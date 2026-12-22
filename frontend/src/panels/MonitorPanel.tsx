import { ChevronLeft } from "lucide-react";

const MonitorPanel = ({ monitors, currentMonitor, setActivePanel, onDeleteMonitor }: { monitors: any, currentMonitor: number | null, setActivePanel: React.Dispatch<React.SetStateAction<number>>, onDeleteMonitor: (monitorId: number, monitorName: string) => void }) => {
    if (currentMonitor === null) {
        setActivePanel(1)
        return null
    }

    const currentMonitorData = monitors.find((monitor: any) => monitor.id === currentMonitor)

    if (!currentMonitorData) {
        setActivePanel(1)
        return null
    }

    return (
        <div className="panel">
            <div className="panel-header">
                <button className="circle-button" onClick={() => setActivePanel(1)}><ChevronLeft className="circle-button-icon" /></button>
                <h2>{currentMonitorData.name}</h2>
            </div>
            <button className="primary-button-danger" onClick={() => onDeleteMonitor(currentMonitorData.id, currentMonitorData.name)}>Удалить</button>
        </div>
    )
}

export default MonitorPanel