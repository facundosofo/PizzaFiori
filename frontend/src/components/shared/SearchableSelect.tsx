import { useState, useMemo, useRef, useEffect } from "react";
import { createPortal } from "react-dom";
import { ChevronDownIcon } from "./Icons";
import "../../styles/shared/searchable-select.css";

export interface SelectOption {
  value: number;
  label: string;
  disabled?: boolean;
}

interface SearchableSelectProps {
  options: SelectOption[];
  value: number;
  onChange: (value: number) => void;
  placeholder?: string;
  searchPlaceholder?: string;
  searchable?: boolean;
  id?: string;
  disabled?: boolean;
  className?: string;
}

const SearchableSelect = ({
  options,
  value,
  onChange,
  placeholder = "Seleccionar...",
  searchPlaceholder = "Buscar...",
  searchable = true,
  id,
  disabled = false,
  className = "",
}: SearchableSelectProps) => {
  const [isOpen, setIsOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const [dropdownPosition, setDropdownPosition] = useState({
    top: 0,
    left: 0,
    width: 0,
    maxHeight: 320,
    placement: "bottom" as "bottom" | "top",
  });
  const containerRef = useRef<HTMLDivElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);
  const DROPDOWN_MARGIN = 8;
  const DROPDOWN_MIN_HEIGHT = 160;
  const DROPDOWN_MAX_HEIGHT = 320;

  const selectedOption = useMemo(() => {
    return options.find((opt) => opt.value === value);
  }, [options, value]);

  const filteredOptions = useMemo(() => {
    if (!searchable || !searchTerm) return options;
    return options.filter((option) =>
      option.label.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [options, searchTerm, searchable]);

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setIsOpen(false);
        setSearchTerm("");
      }
    };

    let positionFrame: number | null = null;

    const updatePosition = (rect: DOMRect) => {
      const viewportHeight = window.innerHeight;
      const spaceBelow = viewportHeight - rect.bottom - DROPDOWN_MARGIN;
      const spaceAbove = rect.top - DROPDOWN_MARGIN;

      const shouldOpenUp = spaceBelow < DROPDOWN_MIN_HEIGHT && spaceAbove > spaceBelow;
      const rawMaxHeight = shouldOpenUp ? spaceAbove : spaceBelow;
      const boundedMaxHeight = Math.max(
        DROPDOWN_MIN_HEIGHT,
        Math.min(DROPDOWN_MAX_HEIGHT, rawMaxHeight - DROPDOWN_MARGIN),
      );

      const top = shouldOpenUp
        ? Math.max(DROPDOWN_MARGIN, rect.top - boundedMaxHeight - DROPDOWN_MARGIN)
        : rect.bottom + DROPDOWN_MARGIN;

      setDropdownPosition((current) => {
        const nextPosition = {
          top,
          left: rect.left,
          width: rect.width,
          maxHeight: boundedMaxHeight,
          placement: shouldOpenUp ? "top" as const : "bottom" as const,
        };

        return current.top === nextPosition.top &&
          current.left === nextPosition.left &&
          current.width === nextPosition.width &&
          current.maxHeight === nextPosition.maxHeight &&
          current.placement === nextPosition.placement
          ? current
          : nextPosition;
      });
    };

    const schedulePositionUpdate = () => {
      if (positionFrame !== null) {
        cancelAnimationFrame(positionFrame);
      }

      let previousRect: DOMRect | null = null;
      let stableFrames = 0;

      const trackPosition = () => {
        const container = containerRef.current;
        if (!container) return;

        const rect = container.getBoundingClientRect();
        updatePosition(rect);

        const isStable = previousRect !== null &&
          Math.abs(rect.left - previousRect.left) < 0.1 &&
          Math.abs(rect.top - previousRect.top) < 0.1 &&
          Math.abs(rect.width - previousRect.width) < 0.1 &&
          Math.abs(rect.height - previousRect.height) < 0.1;

        stableFrames = isStable ? stableFrames + 1 : 0;
        previousRect = rect;
        positionFrame = stableFrames < 2 ? requestAnimationFrame(trackPosition) : null;
      };

      positionFrame = requestAnimationFrame(trackPosition);
    };

    if (isOpen) {
      document.addEventListener("mousedown", handleClickOutside);
      window.addEventListener("scroll", schedulePositionUpdate, true);
      window.addEventListener("resize", schedulePositionUpdate);
      schedulePositionUpdate();
      // Focus en el input cuando se abre
      if (searchable) {
        setTimeout(() => searchInputRef.current?.focus(), 0);
      }
    }

    return () => {
      document.removeEventListener("mousedown", handleClickOutside);
      window.removeEventListener("scroll", schedulePositionUpdate, true);
      window.removeEventListener("resize", schedulePositionUpdate);
      if (positionFrame !== null) {
        cancelAnimationFrame(positionFrame);
      }
    };
  }, [isOpen, searchable]);

  const handleSelect = (optionValue: number) => {
    onChange(optionValue);
    setIsOpen(false);
    setSearchTerm("");
  };

  const handleToggle = () => {
    if (!disabled) {
      setIsOpen(!isOpen);
      setSearchTerm("");
    }
  };

  return (
    <div
      ref={containerRef}
      className={`searchable-select ${isOpen ? "open" : ""} ${disabled ? "disabled" : ""} ${className}`}
      id={id}
    >
      {/* Selector principal */}
      <div className="searchable-select-trigger" onClick={handleToggle}>
        <span className={`searchable-select-value ${!selectedOption ? "placeholder" : ""}`}>
          {selectedOption ? selectedOption.label : placeholder}
        </span>
        <ChevronDownIcon className={`searchable-select-icon ${isOpen ? "rotated" : ""}`} size={20} />
      </div>

      {/* Dropdown con búsqueda */}
      {isOpen && createPortal(
        <div 
          className={`searchable-select-dropdown ${dropdownPosition.placement === "top" ? "open-up" : "open-down"}`}
          style={{
            top: `${dropdownPosition.top}px`,
            left: `${dropdownPosition.left}px`,
            width: `${dropdownPosition.width}px`,
            maxHeight: `${dropdownPosition.maxHeight}px`,
          }}
          onMouseDown={(e) => e.stopPropagation()}
        >
          {searchable && (
            <div className="searchable-select-search">
              <input
                ref={searchInputRef}
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder={searchPlaceholder}
                className="searchable-select-input"
                onMouseDown={(e) => e.stopPropagation()}
              />
            </div>
          )}

          <div className="searchable-select-options">
            {filteredOptions.length === 0 ? (
              <div className="searchable-select-empty">No se encontraron resultados</div>
            ) : (
              filteredOptions.map((option) => (
                <div
                  key={option.value}
                  className={`searchable-select-option ${option.value === value ? "selected" : ""} ${
                    option.disabled ? "disabled" : ""
                  }`}
                  onClick={(e) => {
                    e.stopPropagation();
                    if (!option.disabled) {
                      handleSelect(option.value);
                    }
                  }}
                  onMouseDown={(e) => e.stopPropagation()}
                >
                  {option.label}
                </div>
              ))
            )}
          </div>
        </div>,
        document.body
      )}
    </div>
  );
};

export default SearchableSelect;
