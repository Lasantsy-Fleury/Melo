declare namespace JSX {
  interface IntrinsicElements {
    'midi-visualizer': React.DetailedHTMLProps<
      React.HTMLAttributes<HTMLElement>,
      HTMLElement
    > & {
      src?: string
      type?: string
    }
  }
}
