from src.common.enums import ProviderType
from src.worker.providers.base import BaseProvider
from src.worker.providers.generic_html import GenericHTMLProvider

PROVIDERS: dict[ProviderType, type[BaseProvider]] = {
    ProviderType.GENERIC_HTML: GenericHTMLProvider,
}
