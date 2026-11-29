using Workerd = import "/workerd/workerd.capnp";

const config :Workerd.Config = (
  services = [
    (name = "application", worker = (
      compatibilityDate = "2025-12-02",
      modules = [(name = "worker.mjs", esModule = embed "worker.mjs")],
      bindings = [(name = "MY_DURABLE_OBJECT", durableObjectNamespace = (className = "FibonacciDurableObject"))],
      durableObjectNamespaces = [(className = "FibonacciDurableObject", uniqueKey = "local-fibonacci-witness", enableSql = true)],
      durableObjectStorage = (localDisk = "storage")
    )),
    (name = "storage", disk = (path = "storage", writable = true)),
    (name = "observer", worker = (
      compatibilityDate = "2025-12-02",
      modules = [(name = "counter-check.mjs", esModule = embed "counter-check.mjs")],
      bindings = [
        (name = "APP", service = "application"),
        (name = "START", text = "START_VISIT"),
        (name = "END", text = "END_VISIT")
      ]
    ))
  ]
);
