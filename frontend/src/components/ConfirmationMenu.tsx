import { useEffect, useId } from "react"
import { createPortal } from "react-dom"
import "./ConfirmationMenu.css"

export type ConfirmationButtonType = "primary" | "danger" | "secondary"

interface ConfirmationMenuProps {
    isOpen: boolean
    onOpenChange: (isOpen: boolean) => void
    onConfirm: () => void | Promise<void>
    title: string
    description: string
    confirmText: string
    confirmButtonType: ConfirmationButtonType
    cancelText?: string
    cancelButtonType?: ConfirmationButtonType
    surfaceColor?: string
}

const ConfirmationMenu = ({
    isOpen,
    onOpenChange,
    onConfirm,
    title,
    description,
    confirmText,
    confirmButtonType,
    cancelText = "Отмена",
    cancelButtonType = "secondary",
    surfaceColor = "var(--surface)",
}: ConfirmationMenuProps) => {
    const titleId = useId()
    const descriptionId = useId()

    useEffect(() => {
        if (!isOpen) return

        const handleKeyDown = (event: KeyboardEvent) => {
            if (event.key === "Escape") onOpenChange(false)
        }

        document.addEventListener("keydown", handleKeyDown)
        return () => document.removeEventListener("keydown", handleKeyDown)
    }, [isOpen, onOpenChange])

    if (!isOpen) return null

    const handleConfirm = async () => {
        await onConfirm()
        onOpenChange(false)
    }

    return createPortal(
        <div className="confirmation-menu-overlay">
            <section
                className="confirmation-menu"
                role="dialog"
                aria-modal="true"
                aria-labelledby={titleId}
                aria-describedby={descriptionId}
                style={{ backgroundColor: surfaceColor }}
            >
                <div className="confirmation-menu-content">
                    <h2 id={titleId}>{title}</h2>
                    <h4 id={descriptionId} className="confirmation-menu-description">
                        {description}
                    </h4>
                </div>
                <div className="confirmation-menu-actions">
                    <button
                        type="button"
                        className={`confirmation-menu-button confirmation-menu-button--${confirmButtonType}`}
                        onClick={handleConfirm}
                    >
                        {confirmText}
                    </button>
                    <button
                        type="button"
                        className={`confirmation-menu-button confirmation-menu-button--${cancelButtonType}`}
                        onClick={() => onOpenChange(false)}
                    >
                        {cancelText}
                    </button>
                </div>
            </section>
        </div>,
        document.body,
    )
}

export default ConfirmationMenu
