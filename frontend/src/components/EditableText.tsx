import { useEffect, useRef, useState } from "react";
import { Pencil } from "lucide-react";

type HeadingTag = "h1" | "h2" | "h3" | "h4" | "h5" | "h6"

const EditableText = ({ currentData, setCurrentData, fieldKey, as: Tag = "h2", editButtonClassName = "" }: { currentData: any, setCurrentData: (value: any) => void, fieldKey: string, as?: HeadingTag, editButtonClassName?: string }) => {
    const [editing, setEditing] = useState(false)
    const inputRef = useRef<HTMLInputElement | null>(null)

    useEffect(() => {
        const clickListener = (ev: MouseEvent) => {
            if (inputRef.current && !inputRef.current.contains(ev.target as Node)) {
                setEditing(false)
            }
        }

        document.addEventListener("mousedown", clickListener)
        return () => {document.removeEventListener("mousedown", clickListener)}
    }, [])

    return <div className="editable-text">
        {!editing ? <Tag>{currentData[fieldKey]}</Tag> : <input ref={inputRef} value={currentData[fieldKey]} onChange={(e) => setCurrentData((prev: any) => ({
            ...prev,
            [fieldKey]: e.target.value
        }))} className="card-input flex"></input>}
        {!editing && <button className={`circle-button ${editButtonClassName}`} onClick={() => setEditing(true)}><Pencil className="circle-button-icon" /></button>}
    </div>
}

export default EditableText