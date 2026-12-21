import logo from "../public/logo.png";

const Header = () => {
    return <div className="header">
        <img src={logo} alt="logo" className="logo" />
        <h1>WebRipple</h1>
    </div>
}

export default Header