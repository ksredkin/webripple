import { ChevronLeft, Link, Menu, FileDiff, Clock } from "lucide-react"
import { useState } from "react"
import { API_HOST, API_PORT } from "../constants"

const INTERVALS = [
  { label: "5 мин", value: 300 },
  { label: "15 мин", value: 900 },
  { label: "30 мин", value: 1800 },
  { label: "1 час", value: 3600 },
  { label: "6 часов", value: 21600 },
  { label: "1 день", value: 86400 },
  { label: "1 неделя", value: 604800 },
]

const MonitorCreatePanel = ({setActivePanel, initData, syncMonitors}: {setActivePanel: React.Dispatch<React.SetStateAction<number>>, initData: string, syncMonitors: () => Promise<void>}) => {
    const [sourceUrl, setSourceUrl] = useState("")
    const [activeRuleType, setActiveRuleType] = useState("changed")
    const [checkInterval, setCheckInterval] = useState(300)

    const createMonitor = async () => {
        const payload = {"provider": "generic_html", "source_url": sourceUrl, "interval_seconds": checkInterval, "rules": [{"type": activeRuleType}]}

        const response = await fetch(
            `http://${API_HOST}:${API_PORT}/monitors/`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    ...(initData && { "X-MAX-Init-Data": initData })
                },
                body: JSON.stringify(payload),
            },
        )

        if (!response.ok) {
            throw new Error(`Ошибка сервера: ${response.status}`)
        }

        await syncMonitors()
        setActivePanel(1)
    }

    return <div className="panel">
        <div className="panel-header">
            <button className="circle-button" onClick={() => setActivePanel(1)}><ChevronLeft className="circle-button-icon" /></button>
            <h2>Создание монитора</h2>
        </div>
        <div className="card">
            <h3 className="card-header"><Link className="icon" />Ссылка на сайт</h3>
            <input className="card-input" placeholder="https://example.com" value={sourceUrl} onChange={((e) => {setSourceUrl(e.target.value)})}></input>
        </div>
        <div className="card">
            <h3 className="card-header"><Menu className="icon" />Что проверять?</h3>
            <button className={`card-button ${activeRuleType == "changed" && "on"}`} onClick={() => setActiveRuleType("changed")}><FileDiff className="icon"/>Любое изменение на странице</button>
        </div>
        <div className="card">
            <h3 className="card-header"><Clock className="icon" />Как часто проверять?</h3>
            <div className="card-value-list">
                {INTERVALS.map(({label, value}) => <button className={`card-circle-button ${checkInterval == value && "on"}`} onClick={() => setCheckInterval(value)}>{label}</button>)}
            </div>
        </div>
        <div className="panel-bottom">
            <button className={`${(sourceUrl.includes("https://") && sourceUrl.includes(".")) ? "primary-button": "primary-button-disabled"}`} onClick={() => {if ((sourceUrl.includes("https://") && sourceUrl.includes("."))) {createMonitor()}}}>Создать монитор</button>
        </div>
    </div>
}

export default MonitorCreatePanel