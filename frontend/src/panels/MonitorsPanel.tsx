import { ChevronRight, Monitor } from "lucide-react"

const pluralRu = new Intl.PluralRules("ru-RU")

const formatWord = (value: number, words: Record<string, string>) => {
  return `${value} ${words[pluralRu.select(value)]}`
}

const formatInterval = (totalSeconds: number): string => {
  const days = Math.floor(totalSeconds / 86400)
  const hours = Math.floor((totalSeconds % 86400) / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = totalSeconds % 60

  const parts = [
    days > 0 && formatWord(days, { one: "день", few: "дня", many: "дней" }),
    hours > 0 && formatWord(hours, { one: "час", few: "часа", many: "часов" }),
    minutes > 0 && formatWord(minutes, { one: "минуту", few: "минуты", many: "минут" }),
    seconds > 0 && formatWord(seconds, { one: "секунду", few: "секунды", many: "секунд" }),
  ].filter(Boolean)

  return parts.length > 0 ? `Каждые ${parts.join(" ")}` : "Не задано"
}

const MonitorsPanel = ({setActivePanel, monitors, setCurrentMonitor}: {setActivePanel: React.Dispatch<React.SetStateAction<number>>, monitors: any, setCurrentMonitor: React.Dispatch<React.SetStateAction<number | null>>}) => {
    return <div className="panel">
        <div className="panel-header">
            <h2>Ваши мониторы</h2>
            <button className="left-margin" onClick={() => setActivePanel(3)}>+ Добавить</button>
        </div>
        {monitors.length === 0 ? <p>Мониторов пока нет</p> : monitors.map((monitor: any) => {
        return <div key={monitor.id} className="monitor-card" onClick={() => {setActivePanel(4); setCurrentMonitor(monitor.id)}}>
            <Monitor />
            <div className="monitor-card-left">
                <h4>{monitor.name}</h4>
                <h5 className="monitor-card-interval">{formatInterval(monitor.interval_seconds)}</h5>
            </div>
            <ChevronRight className="monitor-card-chevron" />
        </div>
        })}
    </div>
}

export default MonitorsPanel