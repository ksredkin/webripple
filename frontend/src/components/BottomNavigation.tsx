import { House, Settings } from "lucide-react"; 

const BottomNavigation = ({ activePanel, setActivePanel }: { activePanel: number, setActivePanel: React.Dispatch<React.SetStateAction<number>> }) => {
    return <div className="bottom-navigation">
        <button className={`bottom-navigation-button ${(activePanel == 1) && "on"}`} onClick={() => setActivePanel(1)}>
            <House className="bottom-navigation-button-icon" />
            <h4>Главная</h4>
        </button>
        <button className={`bottom-navigation-button ${(activePanel == 2) && "on"}`} onClick={() => setActivePanel(2)}>
            <Settings className="bottom-navigation-button-icon" />
            <h4>Настройки</h4>
        </button>
    </div>
}

export default BottomNavigation