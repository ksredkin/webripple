import { ChevronLeft, ChevronRight, Save, Link, Menu, FileDiff, Clock } from "lucide-react"
import { useState } from "react";
import EditableText from "../components/EditableText";
import { API_HOST, API_PORT } from "../constants"

const INTERVALS = [
  { label: "5 мин", value: 300 },
  { label: "15 мин", value: 900 },
  { label: "30 мин", value: 1800 },
  { label: "1 час", value: 3600 },
  { label: "2 часа", value: 7200 },
  { label: "3 часа", value: 10800 },
  { label: "6 часов", value: 21600 },
  { label: "12 часов", value: 43200 },
  { label: "1 день", value: 86400 },
  { label: "1 неделя", value: 604800 },
]

const MonitorPanel = ({ monitors, currentMonitor, setActivePanel, onDeleteMonitor, onBackWithUnsavedChanges, initData, syncMonitors }: { monitors: any, currentMonitor: number | null, setActivePanel: React.Dispatch<React.SetStateAction<number>>, onDeleteMonitor: (monitorId: number, monitorName: string) => void, onBackWithUnsavedChanges: () => void, initData: string, syncMonitors: () => Promise<void> }) => {
    if (currentMonitor === null) {
        setActivePanel(1)
        return null
    }

    const [oldMonitorData, setOldMonitorData] = useState(monitors.find((monitor: any) => monitor.id === currentMonitor))
    const [currentMonitorData, setCurrentMonitorData] = useState(monitors.find((monitor: any) => monitor.id === currentMonitor))

    if (!currentMonitorData) {
        setActivePanel(1)
        return null
    }

    const hasUnsavedChanges = oldMonitorData.name !== currentMonitorData.name
        || oldMonitorData.source_url !== currentMonitorData.source_url
        || oldMonitorData.interval_seconds !== currentMonitorData.interval_seconds
        || JSON.stringify(oldMonitorData.rules) !== JSON.stringify(currentMonitorData.rules)

    const handleBack = () => {
        if (hasUnsavedChanges) {
            onBackWithUnsavedChanges()
            return
        }

        setActivePanel(1)
    }

    const saveChanges = async () => {
        const monitorUpdate: Record<string, unknown> = {}
        if (oldMonitorData.name !== currentMonitorData.name) {
            monitorUpdate.name = currentMonitorData.name
        }
        if (oldMonitorData.source_url !== currentMonitorData.source_url) {
            monitorUpdate.source_url = currentMonitorData.source_url
        }
        if (oldMonitorData.interval_seconds !== currentMonitorData.interval_seconds) {
            monitorUpdate.interval_seconds = currentMonitorData.interval_seconds
        }

        let updatedMonitor = {...currentMonitorData}
        if (Object.keys(monitorUpdate).length > 0) {
            const response = await fetch(
                `http://${API_HOST}:${API_PORT}/monitors/${currentMonitorData.id}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                        ...(initData && { "X-MAX-Init-Data": initData })
                    },
                    body: JSON.stringify(monitorUpdate),
                },
            )

            if (!response.ok) {
                throw new Error(`Ошибка сервера: ${response.status}`)
            }

            updatedMonitor = await response.json()
        }

        const oldRules = oldMonitorData.rules ?? []
        const updatedRules = [...(updatedMonitor.rules ?? [])]
        for (const rule of currentMonitorData.rules ?? []) {
            const oldRule = oldRules.find((candidate: any) => candidate.id === rule.id)
            if (oldRule?.condition?.type === rule.condition?.type) {
                continue
            }

            const response = await fetch(
                `http://${API_HOST}:${API_PORT}/rules/${rule.id}`,
                {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                        ...(initData && { "X-MAX-Init-Data": initData })
                    },
                    body: JSON.stringify({type: rule.condition.type}),
                },
            )

            if (!response.ok) {
                throw new Error(`Ошибка сервера: ${response.status}`)
            }

            const updatedRule = await response.json()
            const ruleIndex = updatedRules.findIndex((candidate: any) => candidate.id === rule.id)
            if (ruleIndex >= 0) {
                updatedRules[ruleIndex] = updatedRule
            }
        }

        updatedMonitor = {...updatedMonitor, rules: updatedRules}
        await syncMonitors()
        setOldMonitorData(updatedMonitor)
        setCurrentMonitorData(updatedMonitor)
    }

    const setRuleType = (ruleId: number, type: string) => {
        setCurrentMonitorData((monitor: any) => ({
            ...monitor,
            rules: monitor.rules.map((rule: any) => rule.id === ruleId
                ? {...rule, condition: {...rule.condition, type}}
                : rule),
        }))
    }

    return (
        <div className="panel">
            <div className="panel-header">
                <button className="circle-button" onClick={handleBack}><ChevronLeft className="circle-button-icon" /></button>
                <EditableText currentData={currentMonitorData} setCurrentData={setCurrentMonitorData} fieldKey={"name"} as={"h2"} />
                {hasUnsavedChanges && <button className="circle-button" onClick={() => saveChanges()}><Save className="circle-button-icon" /></button>}
            </div>
            <div className="card">
                <h3 className="card-header"><Link className="icon" />Ссылка на сайт</h3>
                <EditableText currentData={currentMonitorData} setCurrentData={setCurrentMonitorData} fieldKey={"source_url"} as={"h3"} editButtonClassName="editable-text-button-input" />
            </div>
            <div className="card">
                <h3 className="card-header"><Menu className="icon" />Что проверять?</h3>
                {currentMonitorData.rules.map((rule: any) => {
                    const ruleType = rule.condition.type
                    return <button
                        key={rule.id}
                        className="card-button"
                        onClick={() => setRuleType(rule.id, "changed")}
                    >
                        <FileDiff className="icon" />
                        {ruleType === "changed" ? "Любое изменение на странице" : ruleType}
                        <ChevronRight className="icon rule-chevron" onClick={(event) => event.stopPropagation()} />
                    </button>
                })}
            </div>
            <div className="card">
                <h3 className="card-header"><Clock className="icon" />Как часто проверять?</h3>
                <div className="card-value-list">
                    {INTERVALS.map(({label, value}) => <button key={value} className={`card-circle-button ${currentMonitorData.interval_seconds === value && "on"}`} onClick={() => setCurrentMonitorData((monitor: any) => ({...monitor, interval_seconds: value}))}>{label}</button>)}
                </div>
            </div>
            <button className="primary-button-danger" onClick={() => onDeleteMonitor(currentMonitorData.id, currentMonitorData.name)}>Удалить</button>
        </div>
    )
}

export default MonitorPanel