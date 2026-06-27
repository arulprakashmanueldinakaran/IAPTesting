import pkgutil
import langchain_community

print('langchain_community version:', getattr(langchain_community, '__version__', 'unknown'))
print('langchain_community modules:')
print([m.name for m in pkgutil.iter_modules(langchain_community.__path__) if 'chat' in m.name or 'vertex' in m.name])
try:
    import langchain_community.chat_models.vertexai as v
    print('vertexai module imported successfully')
except Exception as e:
    print('vertexai import failed:', type(e).__name__, e)
